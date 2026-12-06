"""Tests for E3a, "E0 plus insurance" (Nov 22, 2026): `python tests/test_e3a.py`.

E3a is E0's prompt, tools and finish with the delivery insurance kept from E1/E2: task-folder
deliverable paths, no placeholders while the model works, checkpoints and restore, the
crash-safe finalizer, the cost ledger and the $10 runaway guard. No checklist, no checks,
no completion gate.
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

from e1 import deliver, tools as e1tools  # noqa: E402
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
    self.mcp_servers, self.final_message, self.logs, self.usages, self.writes = [], "", [], [], []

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
  seen = []

  async def create(**kw):
    seen.append(kw)
    r_ = next(it)
    if isinstance(r_, Exception):
      raise r_
    return r_
  serve.client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)), max_retries=0)
  return seen


def task_layout():
  root = Path(tempfile.mkdtemp())
  t = root / "final_batch4__demo__blind"
  (t / "specs").mkdir(parents=True)
  (t / "task.md").write_text("# Task\n")
  instr = (f"You are working in `{t}`. The project documents are under `{t}/` (read `task.md` there first); write "
           f"your deliverable to `{t}/output/submission.zip`.")
  return root, t, instr, str(t / "output/submission.zip")


def a_zip(text):
  import io
  import zipfile
  b = io.BytesIO()
  with zipfile.ZipFile(b, "w") as z:
    z.writestr("design_basis.md", text)
  return b.getvalue()


E0_SYSTEM = ("You are an expert engineer working on a task in a Linux container with no internet access. Your tools "
             "act inside it, and bash starts in {workdir}. Read the task and the files it points to before you start. "
             "Compute with code, not by hand. Write each deliverable exactly where and in the format the task asks, "
             "then open it again to check it. When you are done, reply without calling a tool: a short summary of "
             "each deliverable, where it is, and the key results.{mcp}")

# ---------------------------------------------------------------- 1. E0's prompt and tools
check("prompt: the system prompt is E0's, word for word (no checklist instructions)", serve.SYSTEM == E0_SYSTEM)
root, t, instr, Z = task_layout()
s1 = FakeSession(root, instr)
zip_ok = a_zip("# Design basis\n")
seen = scripted([reply(calls=[call("bash", command=f"mkdir -p {t}/output && python3 -c \"open('{Z}','wb').write(bytes.fromhex('{zip_ok.hex()}'))\"")]),
                 reply(content="Done: submission.zip written.")])
run(serve.solve(s1))
names = {x["function"]["name"] for x in seen[0]["tools"]}
check("tools: none of the six checklist tools is offered", not names & e1tools.NAMES and "bash" in names)
rec = last_record(s1)
check("finish: the model's first final reply ends the run (no gate, no refusal)",
      rec["harness"]["stop_reason"] == "done" and rec["harness"]["refusals"] == 0 and rec["ledger"]["calls"] == 2)
check("record: deliverables_present is true and the frozen record schema holds",
      rec["harness"]["deliverables_present"] is True and set(rec) == {"v", "ledger", "harness"})
check("insurance: the deliverable tracked is the task folder's output/submission.zip; nothing was written by the harness",
      details(s1, "deliverables")[0]["paths"] == [Z] and not [w for w in s1.writes if not w.endswith(".ple_tmp")])
check("audit: no checklist, check or gate lines are logged",
      not any(details(s1, k) for k in ("checklist", "checklist_item", "check_script", "gate")))

# ---------------------------------------------------------------- 2. insurance
root2, t2, instr2, Z2 = task_layout()
s2 = FakeSession(root2, instr2)
good = a_zip("# good\n")
scripted([reply(calls=[call("bash", command=f"mkdir -p {t2}/output && python3 -c \"open('{Z2}','wb').write(bytes.fromhex('{good.hex()}'))\"")]),
          reply(calls=[call("bash", command=f"printf 'PK broken' > {Z2}")]),
          reply(content="Done.")])
run(serve.solve(s2))
check("insurance: a later broken write is rolled back to the last complete package",
      Path(Z2).read_bytes() == good and last_record(s2)["harness"]["deliverables_present"] is True)

root3, t3, instr3, Z3 = task_layout()
s3 = FakeSession(root3, instr3)
scripted([reply(calls=[call("bash", command=f"mkdir -p {t3}/output && python3 -c \"open('{Z3}','wb').write(bytes.fromhex('{good.hex()}'))\"")]),
          RuntimeError("model endpoint crashed")])
run(serve.solve(s3))
r3 = last_record(s3)
check("insurance: a crash keeps the written package and still sends the record last",
      Path(Z3).read_bytes() == good and s3.logs[-1].startswith("PLE_RECORD ") and r3["harness"]["deliverables_present"] is True)

root4, t4, instr4, Z4 = task_layout()
s4 = FakeSession(root4, instr4)
scripted([reply(content="I could not finish.")])
run(serve.solve(s4))
r4 = last_record(s4)
check("insurance: a run that writes nothing finishes, gets a placeholder at the end, and C4 reports absence",
      r4["harness"]["stop_reason"] == "done" and deliver.is_placeholder(Z4, Path(Z4).read_bytes())
      and r4["harness"]["deliverables_present"] is False)

print(f"\nall {passed} checks passed")
