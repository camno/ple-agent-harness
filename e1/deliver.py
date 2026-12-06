"""Deliverable guarantee (E1 v1.4 section 2 item 1): required paths, placeholder
skeletons, and checks by code that a file exists, parses and is not a placeholder.

General rules only (no task detection): a deliverable is a path the instruction names in
code formatting, either under an output folder or in a sentence that asks for it to be
written. A bare file name (no folder) in such a sentence is a candidate: it becomes a
deliverable only if nothing exists at that path when the harness starts (an existing file
is an input). The model's checklist can add deliverables later; they pass the same filter.
"""

import ast
import csv
import hashlib
import io
import json
import posixpath
import re
import zipfile
from xml.etree import ElementTree as ET

MARKER = "PLE_PLACEHOLDER"
MARKER_B = MARKER.encode()
DIR_MARKER_FILE = ".ple_placeholder"


class Big(bytes):
  """A deliverable too large to read through the bridge (taskbridge reads at most
  10,000,000 bytes at once). The harness keeps a copy inside the container, named by its
  SHA-256, and a status computed there; the bytes value itself is only a short tag."""

  def __new__(cls, digest, size, status, store):
    obj = super().__new__(cls, f"<ple large file {digest}>".encode())
    obj.digest, obj.size, obj.status, obj.store = digest, int(size), status, store
    return obj

_CODE = re.compile(r"`([^`\n]{1,300})`")
_PATHLIKE = re.compile(r"^[\w.\-~/]+(\.[A-Za-z0-9]{1,6}|/)$")
_ASK = re.compile(r"\b(write|save|deliver|produce|create|submit|export|hand over|put)\b", re.I)
OUTPUT_DIRS = ("output", "outputs", "deliverables", "submission", "results")


def _sentences(text):
  return re.split(r"(?<=[.!?:])\s+|\n\s*\n", text)


_BASE = re.compile(r"\bworking in\s+`(/[^`\n]{1,300})`", re.I)


def task_base(instruction, workdir):
  """The task folder the instruction names ("You are working in `/filesystem/<task>`"),
  else the working directory. Relative deliverable paths are resolved against it (E2: E1
  resolved them against the working directory, which put output/submission.zip in the
  wrong folder)."""
  m = _BASE.search(instruction or "")
  if m:
    p = normalize(m.group(1).rstrip("/") + "/", "/")
    if p:
      return p.rstrip("/")
  return workdir.rstrip("/") or "/"


def in_output_dir(path, base):
  """Whether a path lies in (or is) an output folder of the task folder."""
  rel = path[len(base.rstrip("/")) + 1:] if path.startswith(base.rstrip("/") + "/") else path.lstrip("/")
  return any(part.lower() in OUTPUT_DIRS for part in rel.rstrip("/").split("/"))


def inside(path, base):
  b = base.rstrip("/") + "/"
  return path.startswith(b) and path.rstrip("/") != base.rstrip("/")


TEMP_PREFIXES = ("/tmp/", "/var/tmp/", "/dev/", "/proc/", "/run/")


def is_temp(path, base=None):
  """A temporary path outside the task folder (inside it, nothing counts as temporary)."""
  if base is not None and (inside(path, base) or path.rstrip("/") == base.rstrip("/")):
    return False
  return path.startswith(TEMP_PREFIXES)


def resolve(path, workdir, base):
  """Absolute path for a path the task or the model wrote. A relative path is read from
  the working directory (where bash starts) when that lands inside the task folder (the
  model's `task/output/x.zip`), else from the task folder (the task's `output/x.zip`);
  never both, so the task folder's name is not doubled."""
  if path.startswith("/"):
    return normalize(path, "/")
  from_work = normalize(path, workdir)
  if from_work and (inside(from_work, base) or base.rstrip("/") == workdir.rstrip("/")):
    return from_work
  return normalize(path, base)


def extract(instruction, workdir, bare=False):
  """Absolute deliverable paths named by the instruction, in order of first mention,
  relative paths resolved against the task folder (task_base). bare=True returns the
  bare-file-name candidates instead (see the module docstring)."""
  base = task_base(instruction, workdir)
  found, cands = [], []
  for sent in _sentences(instruction):
    asks = bool(_ASK.search(sent))
    for tok in _CODE.findall(sent):
      tok = tok.strip()
      if not _PATHLIKE.match(tok) or tok.startswith(("http", "-")):
        continue
      first = tok.lstrip("./").split("/", 1)[0].lower()
      if first in OUTPUT_DIRS or (asks and "/" in tok.rstrip("/")):
        p = resolve(tok, workdir, base)
        if p and not is_temp(p, base) and p not in found:
          found.append(p)
      elif asks and "/" not in tok and not tok.endswith("/") and "." in tok.strip("."):
        p = resolve(tok, workdir, base)
        if p and not is_temp(p, base) and p not in cands:
          cands.append(p)
  return [c for c in cands if c not in found] if bare else found


def normalize(path, workdir):
  """Absolute normalized path inside the container, or None if it escapes upward."""
  is_dir = path.endswith("/")
  base = posixpath.normpath(workdir or "/")
  p = posixpath.normpath(path if path.startswith("/") else posixpath.join(base, path))
  if not path.startswith("/") and not (p == base or p.startswith(base.rstrip("/") + "/")):
    return None  # a relative path may not leave the working folder
  if p == "/":
    return None
  return p + "/" if is_dir else p


def ext(path):
  return posixpath.splitext(path.rstrip("/"))[1].lower()


# ---------------------------------------------------------------- skeletons
def _zip(members):
  """Deterministic archive: fixed member timestamps, so a placeholder's bytes (and hash)
  are the same whenever it is generated."""
  buf = io.BytesIO()
  with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for name, data in members.items():
      info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
      info.compress_type = zipfile.ZIP_DEFLATED
      info.external_attr = 0o644 << 16
      z.writestr(info, data)
  return buf.getvalue()


def _docx():
  ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
  rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
          '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
  doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
         f'<w:body><w:p><w:r><w:t>{MARKER}</w:t></w:r></w:p></w:body></w:document>')
  return _zip({"[Content_Types].xml": ct, "_rels/.rels": rels, "word/document.xml": doc})


def _xlsx():
  ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
  rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
          '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
  wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>')
  wbrels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
  sheet = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
           f'<sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>{MARKER}</t></is></c></row></sheetData></worksheet>')
  return _zip({"[Content_Types].xml": ct, "_rels/.rels": rels, "xl/workbook.xml": wb,
               "xl/_rels/workbook.xml.rels": wbrels, "xl/worksheets/sheet1.xml": sheet})


def _pdf():
  objs = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
          b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>"]
  out = bytearray(b"%PDF-1.4\n% " + MARKER_B + b"\n")
  offsets = []
  for i, o in enumerate(objs, 1):
    offsets.append(len(out))
    out += b"%d 0 obj" % i + o + b"endobj\n"
  xref = len(out)
  out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
  for off in offsets:
    out += b"%010d 00000 n \n" % off
  out += b"trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
  return bytes(out)


def skeleton(path):
  """Valid placeholder content for `path` (bytes), carrying the marker."""
  e = ext(path)
  if e == ".json":
    return json.dumps({"_ple_placeholder": MARKER}).encode()
  if e in (".zip",):
    return _zip({"PLE_PLACEHOLDER.txt": MARKER})
  if e in (".docx", ".docm"):
    return _docx()
  if e in (".xlsx", ".xlsm"):
    return _xlsx()
  if e == ".pdf":
    return _pdf()
  if e == ".py":
    return f"# {MARKER}\n".encode()
  return f"{MARKER}\n".encode()


# ---------------------------------------------------------------- checks by code
def parses(path, data):
  """Whether `data` is a well-formed file of the type its extension names."""
  if isinstance(data, Big):
    return data.status == "ok"
  if data is None or len(data) == 0:
    return False
  e = ext(path)
  try:
    if e == ".json":
      json.loads(data.decode("utf-8"))
    elif e in (".csv", ".tsv"):
      rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig")), delimiter="\t" if e == ".tsv" else ","))
      return len(rows) > 0
    elif e in (".md", ".txt", ".yaml", ".yml", ".tex", ".html", ".xml", ".dxf", ".ifc", ".inp", ".dat"):
      data.decode("utf-8")
    elif e == ".py":
      ast.parse(data.decode("utf-8"))
    elif e in (".zip", ".docx", ".docm", ".xlsx", ".xlsm", ".pptx"):
      with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None:
          return False
        names = set(z.namelist())
        if e == ".zip":
          return True
        if "[Content_Types].xml" not in names:
          return False
        ET.fromstring(z.read("[Content_Types].xml"))
        return _office_structure(e, z, names)
    elif e == ".pdf":
      return _pdf_parses(data)
  except (ValueError, UnicodeDecodeError, SyntaxError, zipfile.BadZipFile, csv.Error, OSError, KeyError,
          ET.ParseError):
    return False
  return True


W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
S_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
P_NS = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def _office_structure(e, z, names):
  """The parts a reader needs, with their expected root elements."""
  if e in (".docx", ".docm"):
    doc = ET.fromstring(z.read("word/document.xml"))
    return doc.tag == W_NS + "document" and doc.find(W_NS + "body") is not None
  if e in (".xlsx", ".xlsm"):
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    if wb.tag != S_NS + "workbook":
      return False
    sheets = wb.find(S_NS + "sheets")
    if sheets is None or not list(sheets):
      return False
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    targets = {r.get("Id"): r.get("Target") for r in rels.iter(REL_NS + "Relationship")}
    worksheets = 0
    for sh in sheets:
      t = targets.get(sh.get(R_NS + "id"))
      if not t:
        return False
      t = t.lstrip("/")
      t = t if t.startswith("xl/") else posixpath.normpath("xl/" + t)
      if t not in names:
        return False
      ws = ET.fromstring(z.read(t))
      if ws.tag == S_NS + "worksheet":
        if ws.find(S_NS + "sheetData") is None:
          return False
        worksheets += 1
      elif not ws.tag.endswith(("}chartsheet", "}dialogsheet", "}macrosheet")):
        return False  # chart, dialog and macro sheets are ordinary sheet kinds
    return worksheets > 0
  if e == ".pptx":
    pres = ET.fromstring(z.read("ppt/presentation.xml"))
    return pres.tag == P_NS + "presentation"
  return True


def _pdf_parses(data):
  """A real parse with pypdf (pinned in requirements.txt): the document opens and every
  page object loads. Without pypdf, a structural check (header, end marker, cross-reference,
  trailer or root, a page)."""
  try:
    import pypdf  # pylint: disable=import-outside-toplevel
  except ImportError:
    pypdf = None
  if pypdf is not None:
    import logging  # pylint: disable=import-outside-toplevel
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    try:
      reader = pypdf.PdfReader(io.BytesIO(data))
      n = len(reader.pages)
      return n > 0 and all(reader.pages[i] is not None for i in range(n))
    except Exception:  # pylint: disable=broad-exception-caught
      return False
  return (data.startswith(b"%PDF-") and b"%%EOF" in data[-2048:]
          and (b"xref" in data or b"/XRef" in data) and (b"trailer" in data or b"/Root" in data)
          and re.search(rb"/Type\s*/Page\b", data) is not None)


def is_placeholder(path, data):
  if data is None:
    return False
  if isinstance(data, Big):  # judged in the container (marker in the file or any member)
    return data.status == "placeholder"
  if MARKER_B in data:
    return True
  if ext(path) in (".zip", ".docx", ".docm", ".xlsx", ".xlsm", ".pptx"):
    try:
      with zipfile.ZipFile(io.BytesIO(data)) as z:
        for n in z.namelist():
          try:  # one unreadable member (encrypted, corrupt) does not end the scan
            if MARKER_B in z.read(n):
              return True
          except Exception:  # pylint: disable=broad-exception-caught
            continue
    except Exception:  # pylint: disable=broad-exception-caught
      return False
  return False


_STATUS_MEMO = {}


def file_status(path, data):
  """'missing', 'unparseable', 'placeholder' or 'ok' for one file (remembered per path
  and content, so re-judging earlier checkpoints costs nothing)."""
  if data is None:
    return "missing"
  if isinstance(data, Big):
    return data.status if data.status in ("ok", "unparseable", "placeholder") else "unparseable"
  key = (path, hashlib.sha256(data).digest())
  if key not in _STATUS_MEMO:
    if len(_STATUS_MEMO) > 4096:
      _STATUS_MEMO.clear()
    try:
      _STATUS_MEMO[key] = _file_status(path, data)
    except Exception:  # pylint: disable=broad-exception-caught  (any parser failure: unparseable)
      _STATUS_MEMO[key] = "unparseable"
  return _STATUS_MEMO[key]


def _file_status(path, data):
  if is_placeholder(path, data):
    return "placeholder"
  if not parses(path, data):
    return "unparseable"
  return "ok"


def any_real(paths, snapshot):
  """C4: at least one required deliverable exists and is not a placeholder, judged file by
  file (a folder counts when any member is a real file, even next to a placeholder)."""
  for p in paths:
    v = snapshot.get(p)
    if p.endswith("/"):
      if isinstance(v, dict) and any(k != DIR_MARKER_FILE and d is not None and not is_placeholder(k, d)
                                     for k, d in v.items()):
        return True
    elif v is not None and not is_placeholder(p, v):
      return True
  return False


def package_status(paths, snapshot):
  """Per deliverable status from a snapshot {path: bytes | None | {relpath: bytes}}.
  A folder deliverable is ok when it holds at least one non-placeholder file and every
  file in it parses."""
  out = {}
  for p in paths:
    v = snapshot.get(p)
    if p.endswith("/"):
      files = {k: d for k, d in (v or {}).items() if k != DIR_MARKER_FILE}
      if not files:
        out[p] = "placeholder" if v and DIR_MARKER_FILE in v else "missing"
      elif any(is_placeholder(k, d) for k, d in files.items()):
        out[p] = "placeholder"
      elif not all(parses(k, d) for k, d in files.items()):
        out[p] = "unparseable"
      else:
        out[p] = "ok"
    else:
      out[p] = file_status(p, v)
  return out
