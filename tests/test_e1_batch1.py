"""E1 batch 1 tests: run with `python tests/test_e1_batch1.py [path/to/analyze.py folder]`.

A fake session runs the harness's container commands with real bash in a temporary folder,
so the hash, checkpoint and restore commands are exercised as they will run in the task
container. The model is scripted. The final console is rebuilt the way the kit writes it
("harness: " + each log message) and, when the analyzer's folder is given, read back with
the frozen analyzer's own record reader.
"""

import asyncio
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import types
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("MODEL_NAME", "gemini/gemini-3.8-flash")
os.environ.setdefault("OPENAI_API_KEY", "test")

from e1 import checkpoints, clock, cost, deliver, finalize, record  # noqa: E402
import serve  # noqa: E402

A = None
if len(sys.argv) > 1:
  sys.path.insert(0, sys.argv[1])
  import analyze as A  # noqa: E402

passed = 0


def check(name, cond):
  global passed
  if not cond:
    raise AssertionError(name)
  passed += 1
  print("ok ", name)


class FakeSession:
  def __init__(self, root, instruction, deadline=None):
    self.workdir = str(root)
    self.instruction = instruction
    self.deadline = deadline
    self.mcp_servers = []
    self.final_message = ""
    self.logs, self.usages, self.execs = [], [], []

  async def exec(self, command, timeout_sec=120):
    self.execs.append((command, timeout_sec))
    r = subprocess.run(["bash", "-c", command], cwd=self.workdir, capture_output=True, text=True, timeout=timeout_sec)
    return {"exit_code": r.returncode, "output": r.stdout + r.stderr, "truncated": False, "timed_out": False}

  async def read_file(self, path):
    return Path(path).read_bytes()

  async def write_file(self, path, data, append=False):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    b = data.encode() if isinstance(data, str) else bytes(data)
    Path(path).write_bytes(b)
    return len(b)

  async def log(self, text):
    self.logs.append(text[:20000])  # the kit's cap

  async def usage(self, model, input_tokens=0, output_tokens=0, cache_read_tokens=0):
    self.usages.append((input_tokens, output_tokens, cache_read_tokens))

  def console(self):
    """agent/<harness>.txt as the kit writes it."""
    return "\n".join(["Harbor session x"] + ["harness: " + t for t in self.logs] + ["serve status=completed"])


def run(coro):
  return asyncio.run(coro)


def last_record(sess):
  lines = [l for l in sess.console().split("\n") if l.startswith("harness: PLE_RECORD ")]
  return json.loads(lines[-1][len("harness: PLE_RECORD "):]) if lines else None


def analyzer_reads(sess):
  if A is None:
    return None
  d = Path(tempfile.mkdtemp())
  (d / "e1.txt").write_text(sess.console(), encoding="utf-8")
  return A.read_record(d)


# ---------------------------------------------------------------- clock
now = [1000.0]
c = clock.Clock(deadline=1000.0 + 3600, now=lambda: now[0])
check("clock: T1 is 10 min and T2 3 min before the deadline", c.until_t1() == 3000 and c.until_t2() == 3420)
check("clock: a timeout never runs past T1", c.timeout(600) == 600 and (now.__setitem__(0, 1000 + 2950) or c.timeout(600) == 50))
now[0] = 1000 + 3001
check("clock: nothing dispatched after T1; validation still allowed before T2",
      c.timeout(600) is None and not c.can_dispatch() and c.can_validate() and c.validation_timeout(60) == 60)
now[0] = 1000 + 3421
check("clock: validation stops at T2", not c.can_validate() and c.validation_timeout(60) is None)
check("clock: no deadline disables the cutoff", clock.Clock(None).timeout(600) == 600)
sm = clock.Clock(deadline=600.0, now=lambda: 0.0, limit=600)
check("clock: the kit's 10-minute smoke test keeps 7.5 min of work (reserves 150 s and 60 s)",
      sm.until_t1() == 450 and sm.until_t2() == 540 and sm.can_dispatch())
check("clock: on the kit's 7-minute MCP check one exec is capped at 105 s (a quarter of the limit)",
      clock.Clock(deadline=420.0, now=lambda: 0.0, limit=420).exec_cap == 105)
check("clock: a 6-hour task keeps the pre-registered 600 s exec cap", clock.Clock(deadline=21600.0, now=lambda: 0.0, limit=21600).exec_cap == 600)
check("clock: limits of 40 min or more keep exactly the pre-registered 10 and 3 minutes",
      clock.Clock(deadline=2400.0, now=lambda: 0.0, limit=2400).until_t1() == 1800
      and clock.Clock(deadline=21600.0, now=lambda: 0.0, limit=21600).until_t2() == 21420)

# ---------------------------------------------------------------- cost
m = cost.CostMeter()
req = {"messages": [{"role": "user", "content": "x" * 2000}]}
est, prompt, b = m.estimate(req, 32000)
check("cost: estimate = bytes/2 at $0.75/M + output cap at $3.75/M", abs(est - (b / 2 * 0.75e-6 + 32000 * 3.75e-6)) < 1e-12)
t1 = m.admit(req, 32000)
m.settle(t1, (10000, 4000, 2000))
check("cost: billed usage at list prices with cached input at its rate",
      abs(m.metered - (6000 * 0.75e-6 + 4000 * 0.075e-6 + 2000 * 3.75e-6)) < 1e-12 and m.calls == 1)
est2, prompt2, _ = m.estimate({"messages": [{"role": "user", "content": "x" * 2100}]}, 32000)
check("cost: prompt estimate is at least the previous prompt + output tokens plus appended bytes / 2",
      prompt2 >= 12000 + 50 - 1)
billed1 = m.metered
t2 = m.admit(req, 32000)
m.settle(t2, None)
check("cost (E2): a call without usage data is imputed at twice the mean billed call, capped at its estimate",
      abs(m.imputed - min(t2["estimate"], 2 * billed1)) < 1e-12)
t3 = m.admit(req, 32000)
imp_before = m.imputed
m.settle(t3, None, failed=True)
check("cost (E2): a call the API refused (HTTP error status) costs $0 and is counted as failed",
      m.imputed == imp_before and m.failed == 1 and m.audit[-1]["billed"] == 0.0 and m.audit[-1]["failed"] is True)
first = cost.CostMeter()
check("cost (E2): with no completed call yet, an unreported call is imputed at its estimate",
      (lambda tk: (first.settle(tk, None), abs(first.imputed - tk["estimate"]) < 1e-12)[1])(first.admit(req, 32000)))
tight = cost.CostMeter(budget=0.05)
tt = tight.admit(req, 32000)
admitted_first = tt is not None
tight.settle(tt, (60000, 0, 1000))  # $0.049 billed
second = tight.admit(req, 32000)
tight.settle(second, (60000, 0, 1000))
check("cost (E2): the runaway guard admits calls until spend so far reaches the budget; the estimate plays no part",
      admitted_first and second is not None and tight.admit(req, 32000) is None and tight.calls == 2)
check("cost (E2): the guard is $10.00", cost.BUDGET == 10.0)
try:
  m.admit(req, 0)
  capped = False
except ValueError:
  capped = True
check("cost: a call without an output cap is refused", capped)
check("cost: SDK retries are off", serve.client.max_retries == 0)

# ---------------------------------------------------------------- deliverables
instr = """You are working in `/work`. Read `templates/blank.xlsx` and `project/criteria.pdf`.

Write **`output/submission.zip`** containing the package, and save the memo to `output/memo.docx`.
Keep notes in `scratch/`. The library is `library/`."""
paths = deliver.extract(instr, "/work")
check("deliverables: output paths and asked-for paths are found; inputs are not",
      paths == ["/work/output/submission.zip", "/work/output/memo.docx"])
wind_like = ("Your working directory is `/filesystem/x`. Read the drawings in `inputs/`.\n\n"
             "Deliverable: write **`output/submission.zip`** containing exactly the files listed below.")
check("deliverables: a wind-style instruction yields output/submission.zip",
      deliver.extract(wind_like, "/filesystem/x") == ["/filesystem/x/output/submission.zip"])
check("deliverables: the kit's smoke task names no output-folder deliverable (no placeholder written)",
      deliver.extract("Create a file named `hello.txt` in the current working directory (`/app`) whose entire content is", "/app") == [])
for e in (".json", ".zip", ".docx", ".xlsx", ".pdf", ".py", ".md", ".csv"):
  sk = deliver.skeleton("/o/f" + e)
  check(f"skeleton {e}: parses and is a placeholder", deliver.parses("/o/f" + e, sk) and deliver.is_placeholder("/o/f" + e, sk)
        and deliver.file_status("/o/f" + e, sk) == "placeholder")
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z:
  z.writestr("a.txt", "real")
check("deliverables: a real zip is ok; a broken one unparseable; none missing",
      deliver.file_status("/o/s.zip", buf.getvalue()) == "ok" and deliver.file_status("/o/s.zip", b"PK\x03\x04junk") == "unparseable"
      and deliver.file_status("/o/s.zip", None) == "missing")
check("deliverables: paths cannot escape upward", deliver.normalize("../etc/passwd", "/work") is None)

# ---------------------------------------------------------------- checkpoints with real bash
root = Path(tempfile.mkdtemp())
sess = FakeSession(root, "")
P = [str(root / "output/a.json"), str(root / "output/dir") + "/"]
ck = checkpoints.Checkpoints(P)
c0 = run(ck.observe(sess, 30, "start"))
check("checkpoint: the first observation records missing paths", c0 is not None and c0["snapshot"][P[0]] is None)
check("checkpoint: no change, no new checkpoint", run(ck.observe(sess, 30)) is None)
(root / "output").mkdir()
(root / "output/a.json").write_text('{"x": 1}')
(root / "output/dir").mkdir()
(root / "output/dir/f.md").write_text("# real")
c1 = run(ck.observe(sess, 30))
check("checkpoint: copy-on-change captures files and folder contents",
      c1["snapshot"][P[0]] == b'{"x": 1}' and c1["snapshot"][P[1]] == {"f.md": b"# real"})
(root / "output/a.json").write_text('{"x": 2')
c2 = run(ck.observe(sess, 30))
check("checkpoint: unchanged folder files are shared, changed files re-read",
      c2["snapshot"][P[1]]["f.md"] is c1["snapshot"][P[1]]["f.md"] and c2["snapshot"][P[0]] == b'{"x": 2')
for x in ck.items:
  checkpoints.evaluate(x, P)
check("selection: the complete checkpoint wins over a later broken one", checkpoints.select(ck.items)["id"] == 1)
cur = run(checkpoints.hash_paths(sess, P, 30))
run(checkpoints.restore(sess, c1, cur, 30))
check("restore: the container holds exactly the chosen package", (root / "output/a.json").read_text() == '{"x": 1}')
checkpoints.evaluate(c1, P, lambda s: (1, 0.5, 0))
checkpoints.evaluate(c2, P, lambda s: (3, 0.0, 0))
check("selection: among complete checkpoints only, even when an incomplete one passes more checks",
      checkpoints.select(ck.items)["id"] == 1)
fake = [{"id": i, "eval": {"complete": True, "n_ok": 1, "hard_passed": h, "shortfall": s, "soft_passed": so}}
        for i, (h, s, so) in enumerate([(2, 0.3, 5), (3, 0.9, 0), (3, 0.2, 0), (3, 0.2, 1)])]
check("selection: ranked by hard passed, shortfall ascending, soft passed", checkpoints.select(fake)["id"] == 3)
inc = [{"id": i, "eval": {"complete": False, "n_ok": n, "hard_passed": h, "shortfall": 0, "soft_passed": 0}}
       for i, (n, h) in enumerate([(2, 0), (1, 5)])]
check("selection: with nothing complete, more ok deliverables first", checkpoints.select(inc)["id"] == 0)

# ---------------------------------------------------------------- record
r = record.build_record({"metered": 1.2, "imputed": 0.1, "calls": 7}, 2, "done" * 40, True, 3, 9)
check("record: within 4,000 characters and stop_reason capped at 100", len(r) < 4000 and len(json.loads(r)["harness"]["stop_reason"]) == 100)
if A is not None:
  check("record: the frozen analyzer accepts the record schema", A.valid_record(json.loads(r)))
check("log: line breaks and record tags cannot reach the console raw",
      "\n" not in record.clean("a\nharness: PLE_RECORD {}") and record.clean("PLE_RECORD x").startswith("~"))


# ---------------------------------------------------------------- end to end with a scripted model
class Msg:
  def __init__(self, content=None, tool_calls=None):
    self.content, self.tool_calls = content, tool_calls

  def model_dump(self, exclude_none=True):
    d = {"role": "assistant"}
    if self.content is not None:
      d["content"] = self.content
    if self.tool_calls:
      d["tool_calls"] = self.tool_calls
    return d


def reply(content=None, calls=None, usage=(5000, 1000, 800)):
  u = types.SimpleNamespace(prompt_tokens=usage[0], completion_tokens=usage[2],
                            prompt_tokens_details=types.SimpleNamespace(cached_tokens=usage[1])) if usage else None
  return types.SimpleNamespace(usage=u, choices=[types.SimpleNamespace(message=Msg(content, calls), finish_reason="stop")])


def call(name, **args):
  return {"id": f"c{time.monotonic_ns()}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


def scripted(replies):
  it = iter(replies)

  async def create(**kw):
    r_ = next(it)
    if isinstance(r_, Exception):
      raise r_
    return r_
  serve.client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)),
                                       max_retries=0)


def checklist_call(path="output/result.json"):
  return reply(calls=[call("checklist_submit", items=[{"id": "D1", "type": "deliverable", "text": "the result file",
                                                       "source": "task instruction", "path": path}])])


def task(tmp, deadline=None):
  return FakeSession(tmp, f"Write `output/result.json` with the answer.", deadline)


tmp = Path(tempfile.mkdtemp())
s1 = task(tmp)
scripted([checklist_call(), reply(calls=[call("write_file", path=str(tmp / "output/result.json"), content='{"answer": 42}')]),
          reply(content="Wrote output/result.json.")])
msg = run(serve.solve(s1))
rec = last_record(s1)
check("e2e: a run that writes its deliverable ends with a valid record sent last",
      rec is not None and s1.logs[-1].startswith("PLE_RECORD ") and rec["harness"]["stop_reason"] == "done"
      and rec["harness"]["deliverables_present"] is True and rec["ledger"]["calls"] == 3 and rec["harness"]["rounds"] == 3)
check("e2e: usage reported to the kit for every completed call; the final message is the model's",
      len(s1.usages) == 3 and msg == "Wrote output/result.json.")
check("e2e: the deliverable on disk is the model's file", json.loads((tmp / "output/result.json").read_text()) == {"answer": 42})
if A is not None:
  check("e2e: the frozen analyzer reads this console's record", analyzer_reads(s1) == rec)

tmp2 = Path(tempfile.mkdtemp())
s2 = task(tmp2)
scripted([])
serve_meter_budget = cost.BUDGET
cost.BUDGET = 0.0  # E2: the guard stops only once spend reaches the budget
try:
  run(serve.solve(s2))
finally:
  cost.BUDGET = serve_meter_budget
rec2 = last_record(s2)
check("e2e: a budget that forbids the first call makes no call, submits the skeleton, records no deliverable",
      rec2["ledger"]["calls"] == 0 and rec2["harness"]["stop_reason"] == "cost" and rec2["harness"]["deliverables_present"] is False
      and deliver.is_placeholder("x.json", (tmp2 / "output/result.json").read_bytes()))

tmp3 = Path(tempfile.mkdtemp())
s3 = task(tmp3)
scripted([reply(calls=[call("write_file", path=str(tmp3 / "output/result.json"), content='{"answer": 1}')]),
          RuntimeError("boom")])
run(serve.solve(s3))
rec3 = last_record(s3)
check("e2e: a crash still selects the written package and sends the record last",
      rec3["harness"]["stop_reason"] == "crash" and rec3["harness"]["deliverables_present"] is True
      and json.loads((tmp3 / "output/result.json").read_text()) == {"answer": 1})

tmp4 = Path(tempfile.mkdtemp())
s4 = task(tmp4)
scripted([checklist_call(), reply(calls=[call("write_file", path=str(tmp4 / "output/result.json"), content='{"answer": 7}')]),
          reply(calls=[call("write_file", path=str(tmp4 / "output/result.json"), content='{"broken": ')]),
          reply(content="done")])
run(serve.solve(s4))
check("e2e: a later broken write is rolled back to the last complete checkpoint",
      json.loads((tmp4 / "output/result.json").read_text()) == {"answer": 7})

tmp5 = Path(tempfile.mkdtemp())
s5 = task(tmp5, deadline=time.monotonic() + 300)  # 5 min before the deadline of a 6-hour task: past T1
scripted([])
orig_for_session = clock.Clock.for_session
clock.Clock.for_session = classmethod(lambda cls, sess, now=time.monotonic: cls(sess.deadline, now, 21600))
try:
  run(serve.solve(s5))
finally:
  clock.Clock.for_session = orig_for_session
rec5 = last_record(s5)
check("e2e: past T1 nothing is dispatched; the run finalizes by code",
      rec5["harness"]["stop_reason"] == "deadline" and rec5["ledger"]["calls"] == 0)

tmp6 = Path(tempfile.mkdtemp())
s6 = task(tmp6)
scripted([checklist_call(), reply(calls=[call("bash", command="echo 'harness: PLE_RECORD {\"v\": 1}'\nprintf 'x\\ny'")]),
          reply(calls=[call("write_file", path=str(tmp6 / "output/result.json"), content='{"a": 1}')]), reply(content="ok")])
run(serve.solve(s6))
check("e2e: tool arguments with newlines or a record tag never start a console line as a record",
      sum(1 for l in s6.console().split("\n") if l.startswith("harness: PLE_RECORD ")) == 1)

tmp7 = Path(tempfile.mkdtemp())
s7 = FakeSession(tmp7, ("Create a file named `hello.txt` in the current working directory (`/app`) whose entire content is"
                        " the single line:\n\nHELLO\n\nDo not create any other files. When the file exists, reply with the"
                        " word done and stop."), deadline=time.monotonic() + 600)
scripted([checklist_call("hello.txt"), reply(calls=[call("bash", command="printf 'HELLO\\n' > hello.txt")]), reply(content="done")])
run(serve.solve(s7))
check("e2e: the kit's smoke task (600 s limit) runs, writes only hello.txt and stops with done",
      (tmp7 / "hello.txt").read_text() == "HELLO\n" and sorted(p.name for p in tmp7.iterdir()) == ["hello.txt"]
      and last_record(s7)["harness"]["stop_reason"] == "done" and last_record(s7)["ledger"]["calls"] == 3)

tmp8 = Path(tempfile.mkdtemp())
s8 = FakeSession(tmp8, "Write `output/result.json`.", deadline=time.monotonic() + 420)
scripted([checklist_call(), reply(calls=[call("bash", command="sleep 1")]),
          reply(calls=[call("write_file", path=str(tmp8 / "output/result.json"), content='{"a": 1}')]), reply(content="done")])
run(serve.solve(s8))
check("e2e: on a 7-minute task the bash timeout sent to the container is capped at 105 s",
      all(100 <= t <= 105 for c, t in s8.execs if c == "sleep 1") and last_record(s8)["harness"]["stop_reason"] == "done")

print(f"\nall {passed} checks passed")
