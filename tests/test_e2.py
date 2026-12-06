"""Tests for the E2 changes after the E1 pilot (Nov 21, 2026): `python tests/test_e2.py`.

1. Deliverable paths: relative paths resolved against the task folder the instruction
   names; inputs that exist at the start are not deliverables; checklist deliverables
   outside the task folder are not tracked.
2. No placeholders while the model works; the finalizer still fills what is missing.
3. Cost: a runaway guard at $10 of spend (no estimate in the rule); calls the API refused
   with an HTTP error status cost $0.
"""

import asyncio
import json
import os
import subprocess
import sys
import tempfile
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("MODEL_NAME", "gemini/gemini-3.8-flash")
os.environ.setdefault("OPENAI_API_KEY", "test")

import openai  # noqa: E402

from e1 import checkpoints, clock, cost, deliver, finalize, tools  # noqa: E402
import serve  # noqa: E402

passed = 0


def check(name, cond):
  global passed
  if not cond:
    raise AssertionError(name)
  passed += 1
  print("ok ", name)


class FakeSession:
  def __init__(self, root, instruction="", deadline=None):
    self.workdir, self.instruction, self.deadline = str(root), instruction, deadline
    self.mcp_servers, self.final_message, self.logs, self.usages = [], "", [], []
    self.writes = []

  async def exec(self, command, timeout_sec=120):
    r = subprocess.run(["bash", "-c", command], cwd=self.workdir, capture_output=True, text=True, timeout=timeout_sec + 5)
    return {"exit_code": r.returncode, "output": r.stdout + r.stderr, "truncated": False, "timed_out": False}

  async def read_file(self, path):
    return Path(path).read_bytes()

  async def write_file(self, path, data, append=False):
    self.writes.append(path)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    b = data.encode() if isinstance(data, str) else bytes(data)
    Path(path).write_bytes(b)
    return len(b)

  async def log(self, text):
    self.logs.append(text[:20000])

  async def usage(self, model, input_tokens=0, output_tokens=0, cache_read_tokens=0):
    self.usages.append((input_tokens, output_tokens, cache_read_tokens))


def run(coro):
  return asyncio.run(coro)


def last_record(sess):
  lines = [l for l in sess.logs if l.startswith("PLE_RECORD ")]
  return json.loads(lines[-1][len("PLE_RECORD "):]) if lines else None


def details(sess, kind):
  return [json.loads(l[len("PLE_DETAIL "):]) for l in sess.logs if l.startswith("PLE_DETAIL ") and f'"kind": "{kind}"' in l]


def placeholders_under(root):
  return [str(p) for p in Path(root).rglob("*") if p.is_file() and deliver.MARKER_B in p.read_bytes()]


def benchmark_layout():
  """/filesystem-like root with a task folder, its task.md and inputs (as on PLE)."""
  root = Path(tempfile.mkdtemp())
  task = root / "final_batch4__mechanical_task3_demo__blind"
  (task / "specs").mkdir(parents=True)
  (task / "task.md").write_text("# Task\nDeliver output/submission.zip.\n")
  (task / "specs/criteria.docx").write_bytes(b"PK\x03\x04 not really")
  instr = (f"You are working in `{task}`. The project documents are under `{task}/` (read `task.md` there and produce the deliverables it describes). "
           "Write the deliverable to `output/submission.zip` and put every required file in it.")
  return root, task, instr


# ---------------------------------------------------------------- 1. deliverable paths
root, taskdir, instr = benchmark_layout()
check("paths: the task folder named by 'You are working in' is the base",
      deliver.task_base(instr, str(root)) == str(taskdir))
check("paths: with no such sentence the working directory is the base",
      deliver.task_base("Write `hello.txt`.", "/app") == "/app")
ex = deliver.extract(instr, str(root))
check("paths: output/submission.zip resolves inside the task folder, not the working directory",
      str(taskdir / "output/submission.zip") in ex and str(root / "output/submission.zip") not in ex)
s1 = FakeSession(root, instr)
st1 = finalize.RunState(clock.Clock(None), cost.CostMeter(), checkpoints.Checkpoints([]))
run(serve.setup(s1, st1))
check("setup: only the output file is tracked (task folder and task.md are inputs)",
      st1.ckpts.paths == [str(taskdir / "output/submission.zip")])
check("setup: E1's wrong paths are gone: the task folder is skipped as an input, task.md as an existing bare name",
      any(d["kind"] == "deliverables" and str(taskdir) + "/" in d["inputs_skipped"]
          and str(taskdir / "task.md") in d["bare_inputs_skipped"] for d in st1.details))
check("paths: E1's extraction of this instruction (relative to the working directory) is reproduced as the bug",
      str(root / "output/submission.zip") in deliver.extract(instr.replace("You are working in", "You work in"), str(root)))
check("setup: nothing is written (no placeholder at the deliverable, no task.md copy at the root)",
      s1.writes == [] and not (taskdir / "output/submission.zip").exists() and not (root / "task.md").exists()
      and placeholders_under(root) == [])
check("setup: task.md is untouched", (taskdir / "task.md").read_text().startswith("# Task"))

# an output folder that exists at the start is still a deliverable
root2 = Path(tempfile.mkdtemp())
(root2 / "t/output").mkdir(parents=True)
s2 = FakeSession(root2, f"You are working in `{root2}/t`. Save everything in `output/`.")
st2 = finalize.RunState(clock.Clock(None), cost.CostMeter(), checkpoints.Checkpoints([]))
run(serve.setup(s2, st2))
check("setup: an existing output/ folder named by the task stays a deliverable",
      st2.ckpts.paths == [str(root2 / "t/output") + "/"])

# checklist deliverables: inside the task folder tracked, outside refused (nothing written)
st1.base = str(taskdir)
res = run(tools.handle(s1, st1, "checklist_submit", {"items": [
    {"id": "D1", "type": "deliverable", "text": "zip", "source": "task.md", "path": "output/submission.zip"},
    {"id": "D2", "type": "deliverable", "text": "calc", "source": "task.md", "path": str(root / "output/calc.xlsx")}]}))
check("checklist: a relative deliverable resolves inside the task folder and is tracked",
      str(taskdir / "output/submission.zip") in st1.ckpts.paths)
check("checklist: a deliverable outside the task folder is not tracked and the model is told so",
      str(root / "output/calc.xlsx") not in st1.ckpts.paths and "Not tracked" in res and "inside the task folder" in res)
check("checklist: still nothing written", s1.writes == [] and placeholders_under(root) == [])

# ---------------------------------------------------------------- 2. finalizer still fills what is missing
run(finalize.finalize(s1, st1, "deadline"))
z = taskdir / "output/submission.zip"
check("finalizer: a deliverable still missing at the end gets the placeholder, and C4 reports absence",
      z.exists() and deliver.is_placeholder(str(z), z.read_bytes())
      and last_record(s1)["harness"]["deliverables_present"] is False)


# ---------------------------------------------------------------- 3. cost (end to end)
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


def status_error(cls, code, message):
  """An HTTP error response from the API, built without the SDK's HTTP client (its
  version differs between machines); isinstance and status_code are what the harness uses."""
  exc = cls.__new__(cls)
  Exception.__init__(exc, message)
  exc.status_code, exc.message, exc.body = code, message, None
  return exc


quota = status_error(openai.RateLimitError, 429, "Error code: 429 - You exceeded your current quota")
root3 = Path(tempfile.mkdtemp())
(root3 / "t").mkdir()
s3 = FakeSession(root3, f"You are working in `{root3}/t`. Write `output/result.json` with the answer.")
out_path = str(root3 / "t/output/result.json")
scripted([reply(calls=[call("checklist_submit", items=[{"id": "D1", "type": "deliverable", "text": "result",
                                                        "source": "task", "path": "output/result.json"}])]),
          quota,
          reply(calls=[call("write_file", path=out_path, content='{"answer": 42}')]),
          reply(content="Wrote output/result.json.")])
waits = serve.RETRY_WAITS
serve.RETRY_WAITS = (0, 0, 0)
try:
  run(serve.solve(s3))
finally:
  serve.RETRY_WAITS = waits
rec3 = last_record(s3)
calls3 = details(s3, "call")
check("cost e2e: a 429 quota refusal costs $0 (nothing imputed) and the run continues to done",
      rec3["harness"]["stop_reason"] == "done" and rec3["ledger"]["imputed"] == 0
      and sum(1 for c in calls3 if c.get("failed")) == 1 and rec3["ledger"]["calls"] == 4)
check("cost e2e: no placeholder was ever written while the model worked (only its own file)",
      [w for w in s3.writes if not w.endswith(".ple_tmp")] == [] and json.loads(Path(out_path).read_text()) == {"answer": 42})

# a run whose real spend stays under $10 is never stopped for cost, however large the estimates
m = cost.CostMeter()
big = {"messages": [{"role": "user", "content": "x" * 400_000}]}
n_admitted = 0
for _ in range(150):  # 150 calls at about $0.03 each: E1 would have stopped near call 7
  tk = m.admit(big, 64000)
  if tk is None:
    break
  n_admitted += 1
  m.settle(tk, (200_000, 190_000, 2000))
check("cost: 150 realistic calls (about $0.04 each) are all admitted although each is estimated near $0.39",
      n_admitted == 150 and m.metered < 10 and m.audit[0]["estimate"] > 0.3)
check("cost: the guard stops new calls once spend reaches $10",
      (lambda mm: (mm.settle(mm.admit(big, 64000), (4_000_000, 0, 2_000_000)), mm.admit(big, 64000) is None)[1])(cost.CostMeter()))

# ---------------------------------------------------------------- Codex single pass (Nov 21)
# H3: the model cites a path relative to the working directory that already includes the task folder
rel_task = f"{taskdir.name}/output/submission.zip"
cl_paths = __import__("e1.gate", fromlist=["gate"]).deliverable_paths_from_checklist
from e1 import checklist as cl_mod  # noqa: E402
c4 = cl_mod.Checklist()
c4.submit([{"id": "D1", "type": "deliverable", "text": "zip", "source": "task.md", "path": rel_task},
           {"id": "D2", "type": "deliverable", "text": "zip again", "source": "task.md", "path": "output/submission.zip"}])
got4 = cl_paths(c4, str(taskdir), [], str(root), instr)
check("pass H3: 'task/output/x.zip' (from where bash starts) and 'output/x.zip' (from the task folder) are one path",
      got4 == [str(taskdir / "output/submission.zip")])
# H2: temporary paths are never deliverables; an outside path the instruction names verbatim is
instr5 = (f"You are working in `{taskdir}`. Write `output/report.pdf` and a temporary chart to `/tmp/chart.pdf`. "
          f"Also save the signed note at /filesystem/NOTE-001_revA.docx.")
check("pass H2: a temporary path named by the instruction is not extracted",
      deliver.extract(instr5, str(root)) == [str(taskdir / "output/report.pdf")])
c5 = cl_mod.Checklist()
c5.submit([{"id": "D1", "type": "deliverable", "text": "note", "source": "task", "path": "/filesystem/NOTE-001_revA.docx"},
           {"id": "D2", "type": "deliverable", "text": "tmp", "source": "task", "path": "/tmp/chart.pdf"},
           {"id": "D3", "type": "deliverable", "text": "wrong", "source": "x", "path": "/filesystem/output/calc.xlsx"}])
out5 = []
got5 = cl_paths(c5, str(taskdir), out5, str(root), instr5)
check("pass H2: a checklist path outside the task folder is tracked only if the instruction names it verbatim",
      got5 == ["/filesystem/NOTE-001_revA.docx"] and set(out5) == {"/tmp/chart.pdf", "/filesystem/output/calc.xlsx"})


# H1: setup does not hash anything (a light existence test only)
class Counting(FakeSession):
  def __init__(self, *a, **k):
    super().__init__(*a, **k)
    self.commands = []

  async def exec(self, command, timeout_sec=120):
    self.commands.append(command)
    return await super().exec(command, timeout_sec)


root6, taskdir6, instr6 = benchmark_layout()
s6 = Counting(root6, instr6)
st6 = finalize.RunState(clock.Clock(None), cost.CostMeter(), checkpoints.Checkpoints([]))
real_checkpoint = serve.checkpoint


async def no_checkpoint(session, state, reason):
  return None


serve.checkpoint = no_checkpoint  # look at setup's own container calls only
try:
  run(serve.setup(s6, st6))
finally:
  serve.checkpoint = real_checkpoint
check("pass H1: setup's existence check hashes nothing and never touches the task folder recursively",
      s6.commands and not any("sha256sum" in c or "find " in c for c in s6.commands)
      and st6.ckpts.paths == [str(taskdir6 / "output/submission.zip")])
# H5: the guard counts billed spend only
m7 = cost.CostMeter()
t7 = m7.admit(req7 := {"messages": [{"role": "user", "content": "x"}]}, 1000)
m7.metered = 9.98
m7.imputed = 0.03
check("pass H5: $9.98 billed + $0.03 imputed still admits the next call (guard on billed spend only)",
      m7.admit(req7, 1000) is not None)
m7.metered = 10.0
check("pass H5: billed spend of $10.00 stops new calls", m7.admit(req7, 1000) is None)

print(f"\nall {passed} checks passed")
