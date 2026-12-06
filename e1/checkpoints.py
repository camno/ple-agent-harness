"""Copy-on-change checkpoints and snapshot selection (E1 v1.4 section 2 item 7).

After every tool call the harness hashes the required deliverable paths in the container;
if any hash changed it reads the changed files into a new checkpoint. A checkpoint is
identified by the SHA-256 of the bytes actually captured (a file changing between the
hash and the read is recorded as what was read). The first checkpoint is the skeleton
package, so one always exists. Selection is by code alone:
  - if any checkpoint is complete (every deliverable present, parseable, not a
    placeholder), choose among complete ones by (hard passed, shortfall ascending, soft
    passed);
  - otherwise among all by (ok deliverables, hard passed, shortfall ascending, soft passed).
Ties go to the most recent checkpoint.

Every container operation here runs under one deadline (`timeout` seconds for the whole
operation); harness writes are atomic (a temporary file, then `mv`).
"""

import asyncio
import hashlib
import re
import shlex
import time

from . import deliver

READ_LIMIT = 9_500_000  # taskbridge reads at most 10,000,000 bytes in one read_file
MAX_PACKAGE = 64 << 20  # bytes held by the harness (large files stay in the container)
STORE = "/tmp/ple_ckpt"  # container copies of large files, named by SHA-256

# status of a large file, judged inside the container (structure only)
BIG_STATUS = r"""
import codecs, json, sys, zipfile
p, e = sys.argv[1], sys.argv[2]
need = {".docx": "word/document.xml", ".docm": "word/document.xml", ".xlsx": "xl/workbook.xml",
        ".xlsm": "xl/workbook.xml", ".pptx": "ppt/presentation.xml"}
def ok():
  if e in (".zip",) + tuple(need):
    with zipfile.ZipFile(p) as z:
      names = set(z.namelist())
      if not names or z.testzip() is not None:
        return False
      return e == ".zip" or ("[Content_Types].xml" in names and need[e] in names)
  if e == ".pdf":
    with open(p, "rb") as f:
      head = f.read(8); f.seek(0, 2); n = f.tell(); f.seek(max(0, n - 4096)); tail = f.read()
    return head.startswith(b"%PDF-") and b"%%EOF" in tail and b"startxref" in tail
  if e == ".json":
    with open(p, encoding="utf-8") as f:
      json.load(f)
    return True
  if e in (".csv", ".tsv", ".md", ".txt", ".yaml", ".yml", ".tex", ".html", ".xml", ".dxf", ".ifc", ".inp", ".dat"):
    d = codecs.getincrementaldecoder("utf-8")()
    with open(p, "rb") as f:
      for b in iter(lambda: f.read(1 << 20), b""):
        d.decode(b)
    d.decode(b"", final=True)
    return True
  return True
MARK = b"PLE_PLACEHOLDER"
def placeholder():
  if e in (".zip",) + tuple(need):
    try:
      with zipfile.ZipFile(p) as z:
        for n in z.namelist():
          try:  # one unreadable member (encrypted, corrupt) does not end the scan
            with z.open(n) as f:
              tail = b""
              for b in iter(lambda: f.read(1 << 20), b""):
                if MARK in tail + b:
                  return True
                tail = b[-len(MARK):]
          except Exception:
            continue
    except Exception:
      pass
  with open(p, "rb") as f:
    tail = b""
    for b in iter(lambda: f.read(1 << 20), b""):
      if MARK in tail + b:
        return True
      tail = b[-len(MARK):]
  return False
try:
  print("placeholder" if placeholder() else "ok" if ok() else "unparseable")
except Exception:
  print("unparseable")
"""


def sha(data):
  if isinstance(data, deliver.Big):
    return data.digest
  return hashlib.sha256(data).hexdigest()


async def capture_big(session, path, dl):
  """Copy a large file to the container store and judge it there; returns a deliver.Big
  identified by the SHA-256 of the copy actually made."""
  ext = deliver.ext(path)
  cmd = (f"set -e; mkdir -p {STORE}; t=$(mktemp {STORE}/.cap.XXXXXX); cp -- {shlex.quote(path)} \"$t\"; "
         f"h=$(sha256sum -- \"$t\" | cut -c1-64); n=$(stat -c %s -- \"$t\"); mv -f -- \"$t\" {STORE}/$h; "
         f"st=$(python3 -c {shlex.quote(BIG_STATUS)} {STORE}/$h {shlex.quote(ext)} 2>/dev/null || echo unparseable); "
         f"echo \"PLE_BIG $h $n $st\"")
  r = await dl.call(session.exec(cmd, timeout_sec=dl.exec_timeout()))
  for line in reversed(r.get("output", "").splitlines()):
    parts = line.split()
    if len(parts) == 4 and parts[0] == "PLE_BIG" and len(parts[1]) == 64:
      return deliver.Big(parts[1], parts[2], parts[3], f"{STORE}/{parts[1]}")
  raise RuntimeError(f"could not capture large file {path} (exit code {r.get('exit_code')})")


async def read_capture(session, path, size, dl):
  """The bytes of one deliverable: read through the bridge, or a container copy when it
  is over the bridge's single-read limit."""
  if size is not None and size > READ_LIMIT:
    return await capture_big(session, path, dl)
  return await dl.call(session.read_file(path))


async def file_sizes(session, files, dl):
  """{path: size in bytes, or None when the file is gone} in one container call."""
  if not files:
    return {}
  cmd = "; ".join(f"printf '%s\\n' \"$(stat -c %s -- {shlex.quote(f)} 2>/dev/null || echo -)\"" for f in files)
  r = await dl.call(session.exec(cmd, timeout_sec=dl.exec_timeout()))
  lines = r.get("output", "").splitlines()
  if r.get("exit_code") != 0 or r.get("truncated") or len(lines) != len(files):
    raise RuntimeError("size reading failed")
  return {f: (int(v) if v.strip().isdigit() else None) for f, v in zip(files, lines)}


def hash_command(paths):
  parts = []
  for p in paths:
    q = shlex.quote(p.rstrip("/") if p.endswith("/") else p)
    parts.append(
        f'if [ -f {q} ]; then sha256sum -- {q}; '
        f'elif [ -d {q} ]; then printf "DIR\\t%s\\n" {q}; '
        f'printf "COUNT\\t%s\\t%s\\n" "$(find {q} -type f -print0 | tr -dc \'\\000\' | wc -c)" {q}; '
        f'find {q} -type f -print0 | sort -z | xargs -0 -r sha256sum --; '
        f'else printf "MISSING\\t%s\\n" {q}; fi')
  return "; ".join(parts)


def _hash_line(line):
  """(hash, file name) from one sha256sum line, or None. GNU sha256sum starts a line with
  a backslash and escapes the name when it holds a backslash or a line break."""
  escaped = line.startswith("\\")
  if escaped:
    line = line[1:]
  h, sep, name = line.partition("  ")
  if not sep or len(h) != 64 or any(c not in "0123456789abcdef" for c in h) or not name:
    return None
  if escaped:
    out, i = [], 0
    while i < len(name):
      if name[i] == "\\" and i + 1 < len(name):
        out.append({"n": "\n", "r": "\r", "\\": "\\"}.get(name[i + 1], name[i + 1]))
        i += 2
      else:
        out.append(name[i])
        i += 1
    name = "".join(out)
  return h, name


def parse_hashes(paths, output):
  """{path: hash | None | {relpath: hash}} from the hash command's output. Every path must
  be accounted for (a hash, MISSING or DIR line), and a folder must list as many member
  hashes as it has files; otherwise the output is incomplete and ValueError is raised, so
  a truncated or misread output never reads as 'missing' or as a smaller folder."""
  lines = output.split("\n")
  seen, counts = set(), {}
  for line in lines:
    if line.startswith(("MISSING\t", "DIR\t")):
      seen.add(line.split("\t", 1)[1])
    elif line.startswith("COUNT\t"):
      _, n, d = line.split("\t", 2)
      counts[d] = int(n) if n.strip().isdigit() else -1
    else:
      hl = _hash_line(line)
      if hl:
        seen.add(hl[1])
  for p in paths:
    if (p.rstrip("/") if p.endswith("/") else p) not in seen:
      raise ValueError(f"hash output incomplete: no line for {p}")
  result = {p: None for p in paths}
  dirs = {p.rstrip("/"): p for p in paths if p.endswith("/")}
  files = {p: p for p in paths if not p.endswith("/")}
  for line in lines:
    if line.startswith("MISSING\t") or line.startswith("COUNT\t"):
      continue
    if line.startswith("DIR\t"):
      d = line[4:]
      if d in dirs:
        result[dirs[d]] = {}
      continue
    hl = _hash_line(line)
    if hl is None:
      continue
    h, name = hl
    if name in files:  # a file tracked on its own may also lie inside a tracked folder
      result[files[name]] = h
    for d, p in dirs.items():
      if name.startswith(d + "/") and isinstance(result.get(p), dict):
        result[p][name[len(d) + 1:]] = h
  for d, p in dirs.items():
    if isinstance(result[p], dict) and counts.get(d) != len(result[p]):
      raise ValueError(f"hash output incomplete: {p} lists {len(result[p])} of {counts.get(d)} files")
  return result


class Deadline:
  """Seconds left for one bounded operation (several container calls)."""

  def __init__(self, seconds):
    self.end = time.monotonic() + max(0.0, float(seconds))

  def left(self):
    return self.end - time.monotonic()

  async def call(self, coro):
    left = self.left()
    if left <= 0.5:
      coro.close()
      raise asyncio.TimeoutError("operation deadline reached")
    return await asyncio.wait_for(coro, left)

  def exec_timeout(self):
    return max(1, int(self.left()))


async def hash_paths(session, paths, timeout, dl=None):
  if not paths:
    return {}
  dl = dl or Deadline(timeout)
  r = await dl.call(session.exec(hash_command(paths), timeout_sec=dl.exec_timeout()))
  if r.get("exit_code") != 0 or r.get("truncated") or r.get("timed_out"):
    raise RuntimeError(f"hash command failed (exit code {r.get('exit_code')})")
  return parse_hashes(paths, r.get("output", ""))


async def exists_paths(session, paths, dl):
  """{path: True | False} in one light container call (no hashing: a large input folder
  costs nothing). Raises when the reading is incomplete."""
  if not paths:
    return {}
  cmd = "; ".join(f"if [ -e {shlex.quote(p.rstrip('/') if p.endswith('/') else p)} ]; then echo 1; else echo 0; fi"
                  for p in paths)
  r = await dl.call(session.exec(cmd, timeout_sec=dl.exec_timeout()))
  lines = r.get("output", "").split()
  if r.get("exit_code") != 0 or r.get("truncated") or len(lines) != len(paths):
    raise RuntimeError("existence check failed")
  return {p: v == "1" for p, v in zip(paths, lines)}


async def atomic_write(session, path, data, dl):
  """Write `data` to `path` through a temporary file in the same folder, then mv. A
  large file (deliver.Big) is copied from the container store."""
  tmp = f"{path}.ple_tmp"
  if isinstance(data, deliver.Big):
    q, qt = shlex.quote(path), shlex.quote(tmp)
    r = await dl.call(session.exec(f"if [ -d {q} ] && [ ! -L {q} ]; then echo 'a directory is in the way'; exit 3; fi; "
                                   f"mkdir -p -- \"$(dirname -- {q})\" && cp -- {shlex.quote(data.store)} {qt} && mv -f -- {qt} {q}",
                                   timeout_sec=dl.exec_timeout()))
    if r.get("exit_code") != 0:
      raise RuntimeError(f"could not copy {data.store} to {path}: {r.get('output', '')[:200]}")
    return
  await dl.call(session.write_file(tmp, data))
  q = shlex.quote(path)
  r = await dl.call(session.exec(f"if [ -d {q} ] && [ ! -L {q} ]; then echo 'a directory is in the way'; exit 3; fi; "
                                 f"mv -f -- {shlex.quote(tmp)} {q}", timeout_sec=dl.exec_timeout()))
  if r.get("exit_code") != 0:
    raise RuntimeError(f"could not move {tmp} into place: {r.get('output', '')[:200]}")


class Checkpoints:
  def __init__(self, paths):
    self.paths = list(paths)
    self.items = []  # each: {"id", "hashes", "snapshot", "reason", "eval"}
    # True only right after a successful observation with no harness write since: then the
    # latest checkpoint is what the disk holds (checks may run on the disk itself)
    self.synced = False

  @property
  def latest(self):
    return self.items[-1] if self.items else None

  def add_paths(self, new):
    """Deliverables added later (e.g. from the checklist) join the tracked set."""
    for p in new:
      if p not in self.paths:
        self.paths.append(p)

  async def observe(self, session, timeout, reason="tool call"):
    """Hash the deliverables; on any change, copy changed files into a new checkpoint.
    The whole operation ends within `timeout` seconds. Returns the new checkpoint or None."""
    self.synced = False
    dl = Deadline(timeout)
    hashes = await hash_paths(session, self.paths, timeout, dl)
    last = self.latest
    if last is not None and hashes == last["hashes"]:
      self.synced = True
      return None
    # which files need reading (new or changed), then their sizes in one call
    to_read = []
    for p in self.paths:
      h, old_h = hashes.get(p), (last or {}).get("hashes", {}).get(p)
      old = (last or {}).get("snapshot", {}).get(p)
      if isinstance(h, dict):
        to_read += [p.rstrip("/") + "/" + rel for rel, fh in h.items()
                    if not (isinstance(old_h, dict) and old_h.get(rel) == fh and isinstance(old, dict) and rel in old)]
      elif h is not None and not (h == old_h and old is not None):
        to_read.append(p)
    sizes = await file_sizes(session, list(dict.fromkeys(to_read)), dl)
    snap, ident, total, got = {}, {}, 0, {}

    async def grab(f):
      if f not in got:
        got[f] = await read_capture(session, f, sizes.get(f), dl)
      return got[f]

    for p in self.paths:
      h, old_h = hashes.get(p), (last or {}).get("hashes", {}).get(p)
      old = (last or {}).get("snapshot", {}).get(p)
      if h is None:
        snap[p], ident[p] = None, None
      elif isinstance(h, dict):
        cur, cur_id = {}, {}
        for rel, fh in h.items():
          if isinstance(old_h, dict) and old_h.get(rel) == fh and isinstance(old, dict) and rel in old:
            cur[rel] = old[rel]
          else:
            cur[rel] = await grab(p.rstrip("/") + "/" + rel)
          cur_id[rel] = sha(cur[rel])
          total += len(cur[rel])
        snap[p], ident[p] = cur, cur_id
      elif h == old_h and old is not None:
        snap[p], ident[p] = old, old_h
        total += len(old)
      else:
        data = await grab(p)
        snap[p], ident[p] = data, sha(data)  # identified by the bytes actually captured
        total += len(data)
      if total > MAX_PACKAGE:
        raise ValueError("deliverable package over the checkpoint size limit")
    if last is not None and ident == last["hashes"]:
      self.synced = True
      return None
    ck = {"id": len(self.items), "hashes": ident, "snapshot": snap, "reason": reason, "eval": None}
    self.items.append(ck)
    self.synced = ident == hashes  # bytes changed between hash and read: not in sync
    return ck


def evaluate(ck, paths, checks=None, version=None):
  """Code-only evaluation of a checkpoint; `checks(snapshot)` returns (hard_passed,
  shortfall, soft_passed). Stored on the checkpoint with the version it was made under."""
  hard, shortfall, soft = checks(ck["snapshot"]) if checks else (0, 0.0, 0)
  ck["eval"] = {"hard_passed": hard, "shortfall": shortfall, "soft_passed": soft, "version": version}
  refresh_status(ck, paths)
  return ck["eval"]


def refresh_status(ck, paths):
  """Deliverable statuses of a checkpoint over the paths tracked now, judged on what a
  restore of it would put on disk (view): a path tracked after the checkpoint is judged
  from the checkpoint's copy of it inside a tracked folder, if any."""
  st = deliver.package_status(paths, view(ck, paths))
  ck["eval"].update({"statuses": st, "complete": all(v == "ok" for v in st.values()),
                     "n_ok": sum(v == "ok" for v in st.values())})
  return st


def select(items):
  """The checkpoint to submit among evaluated ones (see module docstring)."""
  done = [c for c in items if c.get("eval")]
  if not done:
    return None
  complete = [c for c in done if c["eval"]["complete"]]
  pool = complete or done
  def key(c):
    e = c["eval"]
    base = (e["hard_passed"], -e["shortfall"], e["soft_passed"], c["id"])
    return base if complete else (e["n_ok"],) + base
  return max(pool, key=key)


def _desired(ck):
  """want(f): the bytes the checkpoint holds for file f, or None (absent). A standalone
  capture of f wins; else the deepest tracked folder of the checkpoint that contains f
  decides (a folder's capture lists all its files); a file no capture covers is absent.
  Also returns every file the checkpoint holds bytes for."""
  snap = ck["snapshot"]
  stand = {k: v for k, v in snap.items() if not k.endswith("/")}
  regions = {k.rstrip("/") + "/": (v if isinstance(v, dict) else {}) for k, v in snap.items() if k.endswith("/")}

  def want(f):
    if f in stand:
      return stand[f]
    inside = [b for b in regions if f.startswith(b)]
    if not inside:
      return None
    b = max(inside, key=len)
    return regions[b].get(f[len(b):])

  held = {f for f, v in stand.items() if v is not None}
  for b, members in regions.items():
    held |= {b + rel for rel in members}
  return want, held


def target_package(ck, paths):
  """One file-level desired state for every tracked path, consistent across any overlap
  of tracked folders and files (nested folders, a file inside a folder, either added
  after the checkpoint). Returns (files, folders, expected):
    files    {absolute file path: bytes, or None to remove}
    folders  {folder path: set of member names to keep, or None to empty it}
    expected {tracked path: the hash reading that verifies the restore}"""
  want, held = _desired(ck)
  files, folders, expected = {}, {}, {}
  for p in paths:
    if p.endswith("/"):
      base = p.rstrip("/") + "/"
      members = {f[len(base):]: want(f) for f in held if f.startswith(base)}
      members = {rel: d for rel, d in members.items() if d is not None}
      for rel, d in members.items():
        files[base + rel] = d
      folders[p] = set(members) or None
      expected[p] = {rel: sha(d) for rel, d in members.items()} or None
    else:
      d = want(p)
      files[p] = d
      expected[p] = None if d is None else sha(d)
  return files, folders, expected


def view(ck, paths):
  """The checkpoint as a snapshot over `paths` (what a restore of it puts on disk)."""
  files, folders, _ = target_package(ck, paths)
  out = {}
  for p in paths:
    if p.endswith("/"):
      base = p.rstrip("/") + "/"
      out[p] = {rel: files[base + rel] for rel in sorted(folders[p])} if folders[p] else None
    else:
      out[p] = files[p]
  return out


def _glob_escape(path):
  return re.sub(r"([\\\[\]*?])", r"\\\1", path)


async def restore(session, ck, current_hashes, timeout, paths=None):
  """Make the container hold exactly the checkpoint's package over every tracked path
  (see target_package): first write every file the package holds (all of them when the
  disk state is unknown, `current_hashes` None), then remove everything else under the
  tracked paths, so an interrupted restore never leaves less than the package. Returns
  True when a hash reading afterwards matches the target exactly."""
  dl = Deadline(timeout)
  paths = list(paths or ck["snapshot"])
  files, folders, expected = target_package(ck, paths)
  unknown = current_hashes is None
  cur_file = {}  # absolute file path -> current hash (None: absent)
  if not unknown:
    for p, h in current_hashes.items():
      if p.endswith("/"):
        for rel, fh in (h or {}).items():
          cur_file[p.rstrip("/") + "/" + rel] = fh
      else:
        cur_file[p] = h
  keep = {f for f, d in files.items() if d is not None}
  # clear the way: a directory where the package has a file, a file where it needs a folder
  # (a tracked folder or a folder between it and one of its files)
  way = []
  for d in folders:
    base = d.rstrip("/")
    way.append(f"if [ -e {shlex.quote(base)} ] && [ ! -d {shlex.quote(base)} ]; then rm -f -- {shlex.quote(base)}; fi")
    for f in sorted(k for k in keep if k.startswith(base + "/")):
      parts = f[len(base) + 1:].split("/")[:-1]
      for i in range(1, len(parts) + 1):
        a = shlex.quote(base + "/" + "/".join(parts[:i]))
        way.append(f"if [ -e {a} ] && [ ! -d {a} ]; then rm -f -- {a}; fi")
  for f in sorted(keep):
    way.append(f"if [ -d {shlex.quote(f)} ] && [ ! -L {shlex.quote(f)} ]; then rm -rf -- {shlex.quote(f)}; fi")
  if way:
    await dl.call(session.exec("; ".join(dict.fromkeys(way)), timeout_sec=dl.exec_timeout()))
  for f, data in files.items():
    if data is not None and (unknown or cur_file.get(f) != sha(data)):
      await atomic_write(session, f, data, dl)
  if unknown:
    cmds = []
    for d in folders:
      base = d.rstrip("/")
      excl = " ".join(f"! -path {shlex.quote(_glob_escape(k))}" for k in sorted(keep) if k.startswith(base + "/"))
      cmds.append(f"if [ -d {shlex.quote(base)} ]; then find {shlex.quote(base)} ! -type d {excl} -delete; fi")
    gone = [f for f in paths if not f.endswith("/") and files.get(f) is None]
    if gone:
      cmds.append("rm -f -- " + " ".join(shlex.quote(f) for f in gone))
    if cmds:
      await dl.call(session.exec("; ".join(cmds), timeout_sec=dl.exec_timeout()))
  else:
    removals = [f for f, h in cur_file.items() if h is not None and f not in keep]
    if removals:
      await dl.call(session.exec("rm -f -- " + " ".join(shlex.quote(r) for r in removals), timeout_sec=dl.exec_timeout()))
  after = await hash_paths(session, paths, timeout, dl)
  return _norm(after) == _norm(expected)


def _norm(hashes):
  """An empty folder and a missing folder are the same package."""
  return {p: (None if isinstance(h, dict) and not h else h) for p, h in hashes.items()}
