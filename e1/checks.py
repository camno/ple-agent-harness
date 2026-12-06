"""Executable checks (E1 v1.4 section 2 item 3).

A check is a Python script the model writes from the requirement text and its cited
inputs. The harness prepends a small prelude:

  D(path)                      -> where a deliverable is for the package being checked
                                  (checks read deliverables only through D; inputs directly)
  report(passed, shortfall=0, case="all", detail="")
                               -> one line per scenario, case or load combination
  reproduce(name, value, units) -> states a decisive derived value this check computed
                                  (value_cite kind "derived" is supported only through it)

Checks run in batches, each batch one exec of at most the exec cap (600 s on PLE tasks),
each check at most 60 s, everything ending by T1 (or by T2 in final validation). The
runner in the container reads every line a check prints and summarizes all cases:
  passed     exit 0, at least one case, no failing case;
  failed     exit 0 and at least one failing case;
  unchecked  no check, no case, an error, a non-zero exit or a timeout.
Shortfall of a failed item: sum over all failing cases of the normalized shortfall
(each clipped to [0, 100]; non-finite or negative counts as 1).
A validation counts only if the runner actually ran and wrote its results, and no check
timed out on a timeout shortened below 60 s by time pressure: otherwise the caller keeps
the checkpoint's earlier evaluation (Runner.run returns ran=False). A check that uses its
full 60 s is unchecked, as pre-registered.
"""

import hashlib
import json
from . import deliver

BASE = "/tmp/ple_checks"
EVAL_BASE = "/tmp/ple_eval"
CHECK_CAP_SEC = 60
SAMPLE = 20

PRELUDE = '''import json as _ple_json, math as _ple_math, os as _ple_os
_PLE_ROOT = _ple_os.environ.get("PLE_ROOT", "")
def D(path):
    """Path of a required deliverable in the package being checked."""
    return _ple_os.path.join(_PLE_ROOT, str(path).lstrip("/")) if _PLE_ROOT else str(path)
def report(passed, shortfall=0.0, case="all", detail=""):
    """One line per scenario/case/load combination. shortfall: normalized (0 when passing)."""
    print("PLE_CHECK " + _ple_json.dumps({"case": str(case)[:80], "pass": bool(passed),
                                          "shortfall": shortfall if isinstance(shortfall, (int, float)) else str(shortfall),
                                          "detail": str(detail)[:120]}, default=str), flush=True)
def reproduce(name, value, units):
    """A decisive derived value this check computed (see value_cite)."""
    print("PLE_VALUE " + _ple_json.dumps({"name": str(name)[:40], "value": value, "units": str(units)[:60]},
                                         default=str), flush=True)
# ---- check written by the model ----
'''

RUNNER = r'''import json, math, os, subprocess, sys, time
spec = json.load(open(sys.argv[1]))
def num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return 1.0
    return min(x, 100.0) if math.isfinite(x) and x >= 0 else 1.0
out = {}
for c in spec["checks"]:
    env = dict(os.environ, PLE_ROOT=spec["root"])
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, c["path"]], capture_output=True, text=True,
                           timeout=c["timeout"], env=env, cwd=spec["cwd"] or None)
    except subprocess.TimeoutExpired:
        out[c["id"]] = {"timeout": True, "secs": round(time.time() - t0, 1)}
        continue
    except Exception as e:
        out[c["id"]] = {"error": repr(e)[:300]}
        continue
    n = nfail = bad = 0
    short = 0.0
    sample, values = [], []
    for line in r.stdout.splitlines():
        if line.startswith("PLE_CHECK "):
            try:
                d = json.loads(line[10:])
            except ValueError:
                bad += 1
                continue
            if not isinstance(d, dict) or not isinstance(d.get("pass"), bool):
                bad += 1
                continue
            n += 1
            if not d["pass"]:
                nfail += 1
                short += num(d.get("shortfall"))
                if len(sample) < %d:
                    sample.append({"case": str(d.get("case"))[:80], "shortfall": num(d.get("shortfall")),
                                   "detail": str(d.get("detail", ""))[:120]})
        elif line.startswith("PLE_VALUE "):
            try:
                v = json.loads(line[10:])
            except ValueError:
                continue
            if isinstance(v, dict) and len(values) < 50:
                values.append(v)
    out[c["id"]] = {"rc": r.returncode, "cases": n, "failing": nfail, "bad_lines": bad,
                    "shortfall": short, "sample": sample, "values": values,
                    "err": r.stderr[-300:], "secs": round(time.time() - t0, 1)}
with open(spec["out"] + ".tmp", "w") as f:
    json.dump(out, f)
os.replace(spec["out"] + ".tmp", spec["out"])
''' % SAMPLE


def script_path(item_id, script):
  h = hashlib.sha256(script.encode()).hexdigest()[:12]
  return f"{BASE}/{item_id}_{h}.py"


def item_status(res):
  """{status, shortfall, cases, failing, sample, values} from one item's runner summary."""
  base = {"status": "unchecked", "shortfall": 0.0, "cases": 0, "failing": 0, "sample": [], "values": []}
  if not res or res.get("timeout") or res.get("error") or res.get("rc") != 0 or res.get("bad_lines"):
    return base
  n, nfail = res.get("cases", 0), res.get("failing", 0)
  if not isinstance(n, int) or n <= 0:
    return base
  out = dict(base, cases=n, failing=nfail, sample=res.get("sample") or [], values=res.get("values") or [])
  if nfail:
    out.update(status="failed", shortfall=float(res.get("shortfall") or 0.0))
  else:
    out["status"] = "passed"
  return out


class Runner:
  def __init__(self):
    self.written = set()  # script paths already in the container
    self.n = 0

  async def _ensure(self, session, dl, path, text):
    if path not in self.written:
      await dl.call(session.write_file(path, text))
      self.written.add(path)

  @staticmethod
  async def _place(session, path, data, dl, atomic_write):
    if isinstance(data, deliver.Big):  # a large file is copied from the container store
      await atomic_write(session, path, data, dl)
    else:
      await dl.call(session.write_file(path, data))

  async def materialize(self, session, ck, dl):
    """Copy a checkpoint's package under /tmp/ple_eval/<id>/ (once); returns the root."""
    root = f"{EVAL_BASE}/{ck['id']}"
    if ck.get("_materialized"):
      return root
    from .checkpoints import atomic_write  # local import: avoids a cycle
    for p, v in ck["snapshot"].items():
      if p.endswith("/") and isinstance(v, dict):
        for rel, data in v.items():
          await self._place(session, root + p.rstrip("/") + "/" + rel, data, dl, atomic_write)
      elif isinstance(v, (bytes, bytearray)):
        await self._place(session, root + p, v, dl, atomic_write)
    ck["_materialized"] = True
    return root

  async def run(self, session, scripts, root_fn, clk, final=False):
    """Runs {item_id: script}. `root_fn(dl)` returns the package root ("" for the disk).
    Returns (statuses, ran): ran is False when there was no time to run every check or
    a batch wrote no results; the caller then keeps the earlier evaluation."""
    from .checkpoints import Deadline  # local import: avoids a cycle
    if not scripts:
      return {}, True
    budget = clk.validation_timeout(10_000) if final else clk.timeout(10_000)
    if budget is None or budget < 10:
      return {}, False
    dl = Deadline(budget)
    try:
      root = await root_fn(dl)
      await self._ensure(session, dl, f"{BASE}/run.py", RUNNER)
      staged = []
      for item_id, script in scripts.items():
        path = script_path(item_id, script)
        await self._ensure(session, dl, path, PRELUDE + script)
        staged.append((item_id, path))
    except Exception:  # pylint: disable=broad-exception-caught
      return {}, False
    cap = clk.exec_cap
    per = max(1, min(CHECK_CAP_SEC, cap - 10))
    batch_n = max(1, int((cap - 10) // per))
    results = {}
    for i in range(0, len(staged), batch_n):
      batch = staged[i:i + batch_n]
      left = dl.left()
      if left < 10:
        return {}, False
      t_each = max(1, min(per, int((left - 8) / len(batch))))
      self.n += 1
      out = f"{BASE}/result_{self.n}.json"
      spec = {"root": root, "cwd": session.workdir, "out": out,
              "checks": [{"id": i_, "path": p_, "timeout": t_each} for i_, p_ in batch]}
      spec_path = f"{BASE}/spec_{self.n}.json"
      try:
        await dl.call(session.write_file(spec_path, json.dumps(spec)))
        total = min(cap, t_each * len(batch) + 8, dl.exec_timeout())
        await dl.call(session.exec(f"python3 {BASE}/run.py {spec_path}", timeout_sec=int(total)))
        got = json.loads((await dl.call(session.read_file(out))).decode("utf-8"))
      except Exception:  # pylint: disable=broad-exception-caught
        return {}, False
      if not isinstance(got, dict):
        return {}, False
      if t_each < CHECK_CAP_SEC and any((got.get(i_) or {}).get("timeout") for i_, _ in batch):
        # a check ran out of a timeout that time pressure had shortened below 60 s: that
        # says nothing about the check, so this validation did not run (keeps the fallback)
        return {}, False
      results.update(got)
    return {i: item_status(results.get(i)) for i in scripts}, True


def summarize(checklist, statuses):
  """Ranking inputs from item statuses: (hard passed, summed shortfall of failed hard
  items, soft passed), plus the per-item view."""
  hard = [x["id"] for x in checklist.of_type("hard")]
  soft = [x["id"] for x in checklist.of_type("soft")]
  unchecked = {"status": "unchecked", "shortfall": 0.0}
  view = {i: statuses.get(i, unchecked)["status"] for i in hard + soft}
  hard_passed = sum(view[i] == "passed" for i in hard)
  shortfall = sum(statuses[i]["shortfall"] for i in hard if view[i] == "failed")
  soft_passed = sum(view[i] == "passed" for i in soft)
  return hard_passed, shortfall, soft_passed, view
