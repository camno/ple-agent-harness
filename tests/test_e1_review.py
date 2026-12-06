"""Tests for the Codex review of branch e1 (Nov 20, 2026): `python tests/test_e1_review.py`.

Finalizer robustness, cutoff bounds, ready fallback, deliverable guarantee, ledger
settlement, cancellation, strict parsing and log encoding.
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

passed = 0


def check(name, cond):
  global passed
  if not cond:
    raise AssertionError(name)
  passed += 1
  print("ok ", name)


class FakeSession:
  def __init__(self, root, instruction="", deadline=None, fail_hash=0):
    self.workdir, self.instruction, self.deadline = str(root), instruction, deadline
    self.mcp_servers, self.final_message, self.logs, self.usages = [], "", [], []
    self.fail_hash = fail_hash  # number of hash commands to fail

  async def exec(self, command, timeout_sec=120):
    if "sha256sum" in command and self.fail_hash > 0:
      self.fail_hash -= 1
      raise RuntimeError("container busy")
    r = subprocess.run(["bash", "-c", command], cwd=self.workdir, capture_output=True, text=True, timeout=timeout_sec + 5)
    return {"exit_code": r.returncode, "output": r.stdout + r.stderr, "truncated": False, "timed_out": False}

  async def read_file(self, path):
    return Path(path).read_bytes()

  async def write_file(self, path, data, append=False):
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


def raises_value(fn):
  try:
    fn()
  except ValueError:
    return True
  return False


def _lock_first_member(raw):
  """Set the 'encrypted' flag of the first member in its local and central headers
  (zipfile.writestr clears it), so reading that member raises RuntimeError."""
  b = bytearray(raw)
  lh = b.find(b"PK\x03\x04")
  cd = b.find(b"PK\x01\x02")
  b[lh + 6] |= 0x1
  b[cd + 8] |= 0x1
  return bytes(b)


def _zip_bytes_with_lock(members):
  b = io.BytesIO()
  with zipfile.ZipFile(b, "w") as z:
    z.writestr("locked.bin", b"secret")
    for name, data, how in members:
      z.writestr(name, data, compress_type=how)
  return _lock_first_member(b.getvalue())


async def _raises(coro):
  try:
    await coro
  except Exception:  # pylint: disable=broad-exception-caught
    return True
  return False


def last_record(sess):
  lines = [l for l in sess.logs if l.startswith("PLE_RECORD ")]
  return json.loads(lines[-1][len("PLE_RECORD "):]) if lines else None


def state_for(sess, paths, clk=None):
  st = finalize.RunState(clk or clock.Clock(None), cost.CostMeter(), checkpoints.Checkpoints(paths))
  return st


# ---------------------------------------------------------------- H1 finalizer
root = Path(tempfile.mkdtemp())
s = FakeSession(root)
A, B = str(root / "out/a.json"), str(root / "out/b.json")
(root / "out").mkdir()
(root / "out/a.json").write_text('{"v": 1}')
st = state_for(s, [A, B])
c0 = run(st.ckpts.observe(s, 30))
checkpoints.evaluate(c0, st.ckpts.paths, None, 0)
(root / "out/a.json").write_text('{"v": 2')  # broken later write
(root / "out/b.json").write_text('{"extra": true}')  # a file the chosen package does not have
s.fail_hash = 2  # the missed-writes hash and the hash before restore fail: the disk state is unknown
msg = run(finalize.finalize(s, st, "done"))
errs = [json.loads(l[len("PLE_DETAIL "):]) for l in s.logs if '"kind": "finalize_error"' in l]
check("review H1: the test really hit the unknown-disk path (two hash failures logged)",
      sum(e["step"] in ("observe", "hash before restore") for e in errs) == 2)
check("review H1: an unknown disk state still restores the chosen package (every file rewritten)",
      json.loads((root / "out/a.json").read_text()) == {"v": 1})
check("review H1: a file the chosen package lacks is removed, then a placeholder fills it",
      deliver.is_placeholder(B, (root / "out/b.json").read_bytes()))
rec = last_record(s)
check("review H1: the record is last and judges the disk actually submitted",
      s.logs[-1].startswith("PLE_RECORD ") and rec["harness"]["deliverables_present"] is True)

root2 = Path(tempfile.mkdtemp())
s2 = FakeSession(root2, fail_hash=99)  # the disk can never be read
st2 = state_for(s2, [str(root2 / "out/x.json")])
run(finalize.finalize(s2, st2, "crash"))
check("review H1: when the disk cannot be read at all, deliverables_present is true (never an invented zero)",
      last_record(s2)["harness"]["deliverables_present"] is True)

root3 = Path(tempfile.mkdtemp())
s3 = FakeSession(root3)
P3 = str(root3 / "out/r.json")
st3 = state_for(s3, [P3])
(root3 / "out").mkdir()
(root3 / "out/r.json").write_bytes(deliver.skeleton(P3))
run(finalize.finalize(s3, st3, "cost"))
check("review H1: only a placeholder on disk: deliverables_present is false (C4)",
      last_record(s3)["harness"]["deliverables_present"] is False)
check("review H1: the hash-only reading recognizes the harness placeholder",
      finalize._present_from_hashes([P3], {P3: checkpoints.sha(deliver.skeleton(P3))}) is False
      and finalize._present_from_hashes([P3], {P3: "0" * 64}) is True)

# ---------------------------------------------------------------- H3 ready fallback
root4 = Path(tempfile.mkdtemp())
s4 = FakeSession(root4)
P4 = str(root4 / "out/r.json")
st4 = state_for(s4, [P4], clock.Clock(deadline=time.monotonic() + 100, limit=21600))  # past T2, before D
st4.checklist.version = 3
(root4 / "out").mkdir()
(root4 / "out/r.json").write_text('{"good": 1}')
ca = run(st4.ckpts.observe(s4, 30))
checkpoints.evaluate(ca, st4.ckpts.paths, lambda _s: (2, 0.0, 0), 2)  # validated under version 2
(root4 / "out/r.json").write_text('{"later": 1}')
run(finalize.finalize(s4, st4, "deadline"))
sel = [json.loads(l[len("PLE_DETAIL "):]) for l in s4.logs if '"kind": "selection"' in l][0]
check("review H3: with no time to validate under the latest version, the ready fallback is submitted",
      sel["how"] == "ready fallback" and json.loads((root4 / "out/r.json").read_text()) == {"good": 1})

# ---------------------------------------------------------------- H4 deliverables
check("review H4: a bare file name the task asks for is a candidate",
      deliver.extract("Write `report.pdf`.", "/w", bare=True) == ["/w/report.pdf"])
root5 = Path(tempfile.mkdtemp())
(root5 / "spec.pdf").write_bytes(b"%PDF-1.4 input")
s5 = FakeSession(root5, "Read `spec.pdf` and write `report.json`.")
st5 = state_for(s5, [])
run(serve.setup(s5, st5))
check("review H4 (E2): setup tracks the missing bare name, writes nothing, and skips the existing input",
      st5.ckpts.paths == [str(root5 / "report.json")] and not (root5 / "report.json").exists()
      and (root5 / "spec.pdf").read_bytes() == b"%PDF-1.4 input")
out = run(serve.run_tool(s5, {"name": "write_file", "arguments": json.dumps({"path": str(root5 / "report.json"), "content": '{"a": 1}'})},
                         {}, clock.Clock(None)))
check("review H4: write_file is atomic (no temporary file left, content in place)",
      out.startswith("wrote") and (root5 / "report.json").read_text() == '{"a": 1}' and not list(root5.glob("*.ple_tmp")))
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z:
  z.writestr("[Content_Types].xml", "<Types/>")
  z.writestr("word/document.xml", "<w:document><unclosed>")
check("review H5: a Word file with broken XML is unparseable", deliver.parses("/o/x.docx", buf.getvalue()) is False)
check("review H5: a PDF without a cross-reference table or pages is unparseable",
      deliver.parses("/o/x.pdf", b"%PDF-1.4\nhello\n%%EOF\n") is False and deliver.parses("/o/x.pdf", deliver.skeleton("/o/x.pdf")))


# ---------------------------------------------------------------- H7, H2: scripted model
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


def scripted(replies):
  it = iter(replies)

  async def create(**kw):
    r_ = next(it)
    if isinstance(r_, BaseException):
      raise r_
    return r_
  serve.client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)), max_retries=0)


root6 = Path(tempfile.mkdtemp())
s6 = FakeSession(root6, "Write `output/r.json`.")
scripted([asyncio.CancelledError()])
run(serve.solve(s6))
r6 = last_record(s6)
check("review H7: a call ended by cancellation is settled (imputed) and the record is still sent last",
      r6["ledger"]["calls"] == 1 and r6["ledger"]["imputed"] > 0 and r6["harness"]["stop_reason"] == "cancelled"
      and s6.logs[-1].startswith("PLE_RECORD "))
m = cost.CostMeter()
tk = m.admit({"x": 1}, 1000)
m.settle(tk, None)
m.settle(tk, (100, 0, 10))
check("review H7: a call is settled once", len(m.audit) == 1 and m.metered == 0)

root7 = Path(tempfile.mkdtemp())
s7 = FakeSession(root7, "Write `output/r.json`.", deadline=time.monotonic() + 600 + 4)  # T1 in about 4 s
s7.mcp_servers = [{"name": "apps"}]


async def hang(session):
  await asyncio.sleep(1000)


orig = serve.connect_mcp
serve.connect_mcp = hang
orig_fs = clock.Clock.for_session
clock.Clock.for_session = classmethod(lambda cls, sess, now=time.monotonic: cls(sess.deadline, now, 21600))
scripted([])
t0 = time.monotonic()
try:
  run(serve.solve(s7))
finally:
  serve.connect_mcp = orig
  clock.Clock.for_session = orig_fs
check("review H2: MCP discovery is bounded by T1 (a hanging server does not hold the run)",
      time.monotonic() - t0 < 30 and any("MCP discovery did not finish" in l for l in s7.logs)
      and last_record(s7)["harness"]["stop_reason"] == "deadline")

# ---------------------------------------------------------------- round 2
from e1 import gate, sources  # noqa: E402

check("round 2 H2: hash output that misses a path is rejected, never read as 'missing'",
      raises_value(lambda: checkpoints.parse_hashes(["/a", "/b"], "MISSING\t/a\n")))
zp = str(root / "out/pkg.zip")
(root / "out/pkg.zip").write_bytes(deliver.skeleton(zp))
time.sleep(2)
check("round 2 H2: a ZIP placeholder written earlier still reads as a placeholder by hash (deterministic bytes)",
      finalize._present_from_hashes([zp], {zp: checkpoints.sha((root / "out/pkg.zip").read_bytes())}) is False)
check("round 2 H5: Codex's five-line fake PDF is unparseable",
      deliver.parses("/o/x.pdf", b"%PDF-1.7\nxref\ntrailer\n/Type /Page\n%%EOF\n") is False)
xb = io.BytesIO()
with zipfile.ZipFile(xb, "w") as z:
  z.writestr("[Content_Types].xml", "<Types/>")
  z.writestr("xl/workbook.xml", '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheets/></workbook>')
check("round 2 H5: a workbook with no sheets is unparseable", deliver.parses("/o/x.xlsx", xb.getvalue()) is False)
check("round 2 H6: page 0 is refused (pages start at 1)", sources._page("page 0") is None and sources._page("page 3") == 3)
cs = Path(tempfile.mkdtemp())
(cs / "m.csv").write_text('id,note,load (kN)\n1,"two\nlines",5.5\n2,plain,7.25\n')
cs_sess = FakeSession(cs)
check("round 2 H6: CSV rows are records (a quoted field may span lines)",
      run(sources.confirm_copied(cs_sess, {"file": "m.csv", "location": "row 3", "value": 7.25, "units": "kN"}, clock.Clock(None)))[0] == "supported"
      and run(sources.confirm_copied(cs_sess, {"file": "m.csv", "location": "row 3", "value": 5.5, "units": "kN"}, clock.Clock(None)))[0] == "unsupported")
check("round 2 M8: a drop of exactly 10% is not a stall; less than 10% is",
      not gate.stalled([{"failed": ["H"], "shortfall": 10.0}, {"failed": ["H"], "shortfall": 9.0}])
      and gate.stalled([{"failed": ["H"], "shortfall": 10.0}, {"failed": ["H"], "shortfall": 9.5}]))

# restore covers deliverables added after the chosen checkpoint
r8 = Path(tempfile.mkdtemp())
s8 = FakeSession(r8)
P8a, P8b = str(r8 / "o/a.json"), str(r8 / "o/b.json")
(r8 / "o").mkdir()
(r8 / "o/a.json").write_text('{"a": 1}')
st8 = state_for(s8, [P8a])
c8 = run(st8.ckpts.observe(s8, 30))
checkpoints.evaluate(c8, st8.ckpts.paths, None, 0)
st8.ckpts.add_paths([P8b])
(r8 / "o/b.json").write_text('{"b": "later"}')
ok8 = run(checkpoints.restore(s8, c8, None, 30, st8.ckpts.paths))
check("round 2 H1: restore covers paths added after the checkpoint (a later file is removed)",
      ok8 and not (r8 / "o/b.json").exists())

# validation runs on a copy unless the disk is known to hold the package
r9 = Path(tempfile.mkdtemp())
s9 = FakeSession(r9)
P9 = str(r9 / "o/r.json")
(r9 / "o").mkdir()
(r9 / "o/r.json").write_text('{"u": 0.5}')
st9 = state_for(s9, [P9])
st9.checklist.submit([{"id": "H1", "type": "hard", "text": "u<=1", "source": "s", "threshold": "1", "inputs": ["x"]}])
st9.checklist.set_script("H1", "import json\nreport(json.load(open(D('%s')))['u'] <= 1)" % P9)
c9 = run(st9.ckpts.observe(s9, 30))
(r9 / "o/r.json").write_text('{"u": 5}')  # the disk changes; the checkpoint still holds u = 0.5
st9.ckpts.synced = False
ev9 = run(gate.validate(s9, st9, c9))
check("round 2 H3: a checkpoint is checked on its own bytes when the disk may differ",
      ev9["checks"]["H1"] == "passed" and (Path("/tmp/ple_eval") / str(c9["id"])).exists())


class Msg:  # noqa: F811
  def __init__(self, content=None, tool_calls=None):
    self.content, self.tool_calls = content, tool_calls

  def model_dump(self, exclude_none=True):
    d = {"role": "assistant"}
    if self.content is not None:
      d["content"] = self.content
    if self.tool_calls:
      d["tool_calls"] = self.tool_calls
    return d


def reply(content=None, calls=None):
  u = types.SimpleNamespace(prompt_tokens=3000, completion_tokens=300, prompt_tokens_details=types.SimpleNamespace(cached_tokens=0))
  return types.SimpleNamespace(usage=u, choices=[types.SimpleNamespace(message=Msg(content, calls), finish_reason="stop")])


def call(tool, **args):
  return {"id": f"c{time.monotonic_ns()}", "type": "function", "function": {"name": tool, "arguments": json.dumps(args)}}


class Flag:
  def __init__(self):
    self.on = False

  def is_set(self):
    return self.on


class CancellableSession(FakeSession):
  """Like taskbridge: once cancelled, every container request raises Cancelled; logs still go."""

  def __init__(self, *a, **k):
    super().__init__(*a, **k)
    self.cancelled = Flag()
    self.after_cancel = 0

  def _gate(self):
    if self.cancelled.on:
      self.after_cancel += 1
      raise serve.taskbridge.Cancelled()

  async def exec(self, command, timeout_sec=120):
    self._gate()
    return await super().exec(command, timeout_sec)

  async def read_file(self, path):
    self._gate()
    return await super().read_file(path)

  async def write_file(self, path, data, append=False):
    self._gate()
    return await super().write_file(path, data, append)


r10 = Path(tempfile.mkdtemp())
s10 = CancellableSession(r10, "Write `output/r.json`.")
P10 = str(r10 / "output/r.json")


def cancel_now():
  s10.cancelled.on = True
  return asyncio.CancelledError()


replies10 = iter([reply(calls=[call("write_file", path=P10, content='{"good": 1}')]), None])


async def create10(**kw):
  r_ = next(replies10)
  if r_ is None:
    raise cancel_now()
  return r_
serve.client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create10)), max_retries=0)
run(serve.solve(s10))
r10rec = last_record(s10)
check("round 3 H1: on cancellation the finalizer makes no container call and still sends the record last",
      s10.after_cancel == 0 and r10rec["harness"]["stop_reason"] == "cancelled" and s10.logs[-1].startswith("PLE_RECORD ")
      and r10rec["ledger"]["calls"] == 2 and r10rec["ledger"]["imputed"] > 0)
check("round 3 H1: deliverables_present comes from the last reading (nothing ran since it)",
      r10rec["harness"]["deliverables_present"] is True)


class FlakyLog(FakeSession):
  async def log(self, text):
    if text.startswith("harness error"):
      raise RuntimeError("socket hiccup")
    await super().log(text)


r11 = Path(tempfile.mkdtemp())
s11 = FlakyLog(r11, "Write `output/r.json`.")
scripted([RuntimeError("boom")])
run(serve.solve(s11))
check("round 2 H7: a crash whose log line fails still reaches the finalizer and the record",
      last_record(s11)["harness"]["stop_reason"] == "crash")

from e1 import tools as e1tools  # noqa: E402
st12 = state_for(None, [])
st12.checklist.submit([{"id": "H1", "type": "hard", "text": "t" * 900, "source": "s", "threshold": "1", "inputs": ["x" * 200] * 20}])
st12.checklist.change("modify", "r" * 400, "s" * 250, item={"id": "H1", "type": "hard", "text": "u" * 900, "source": "s",
                                                             "threshold": "2", "inputs": ["y" * 200] * 20})
e1tools.note_change(st12, st12.checklist.log[-1])
check("round 2 L9: a checklist change is sent as three detail lines, each well under the kit's cap",
      [d["kind"] for d in st12.details] == ["checklist_change", "checklist_change_before", "checklist_change_after"]
      and all(len(json.dumps(d)) < 15000 for d in st12.details))

# ---------------------------------------------------------------- round 3
r13 = Path(tempfile.mkdtemp())
(r13 / "output").mkdir()
(r13 / "output/report.pdf").write_bytes(deliver.skeleton("/x.pdf"))
s13 = FakeSession(r13)
both = [str(r13 / "output") + "/", str(r13 / "output/report.pdf")]
h13 = run(checkpoints.hash_paths(s13, both, 30))
check("round 3 H2: a file tracked on its own and inside a tracked folder is hashed under both",
      isinstance(h13[both[0]], dict) and "report.pdf" in h13[both[0]] and h13[both[1]] is not None)
r14 = Path(tempfile.mkdtemp())
(r14 / "out").mkdir()
(r14 / "out/keep.md").write_text("# keep")
s14 = FakeSession(r14)
D14 = str(r14 / "out") + "/"
st14 = state_for(s14, [D14])
c14 = run(st14.ckpts.observe(s14, 30))
(r14 / "out/extra.md").write_text("# extra")
ok14 = run(checkpoints.restore(s14, c14, None, 30, [D14]))
check("round 3 H2: an unknown-state restore of a folder removes members the package lacks",
      ok14 and sorted(p.name for p in (r14 / "out").iterdir()) == ["keep.md"])
from e1 import checks as e1checks  # noqa: E402
short = clock.Clock(deadline=time.monotonic() + 600 + 14, limit=21600)  # T1 in 14 s: per-check timeout below 60 s


async def disk(dl):
  return ""


st_res, ran_s = run(e1checks.Runner().run(s13, {"slow": "import time\ntime.sleep(30)\nreport(True)"}, disk, short))
check("round 3 H4: a check that times out on a timeout shortened by time pressure means the validation did not run",
      ran_s is False and st_res == {})
from e1 import sources as e1sources  # noqa: E402
check("round 3 H5: units match whole unit tokens only (Pa is not kPa, m is not mm, kN is not kN/m)",
      not e1sources.units_in("Pa", "5 kPa") and e1sources.units_in("kPa", "5 kPa") and not e1sources.units_in("m", "25 mm")
      and not e1sources.units_in("kN", "12 kN/m") and e1sources.units_in("kN/m", "12 kN/m")
      and e1sources.units_in("N/mm2", "250 N/mm²") and e1sources.units_in("ft lb", "30 ft lb"))


class SlowLog(FakeSession):
  async def log(self, text):
    if text.startswith("PLE_DETAIL"):
      await asyncio.sleep(0.2)
    await super().log(text)


r15 = Path(tempfile.mkdtemp())
s15 = SlowLog(r15)
st15 = state_for(s15, [], clock.Clock(deadline=time.monotonic() + 12, limit=21600))
for i in range(200):
  st15.note("filler", i=i)
t15 = time.monotonic()
run(finalize.finalize(s15, st15, "deadline"))
check("round 3 H3: details share one budget and the record still goes out last, in time",
      s15.logs[-1].startswith("PLE_RECORD ") and time.monotonic() - t15 < 12
      and sum(l.startswith("PLE_DETAIL") for l in s15.logs) < 200)

# ---------------------------------------------------------------- round 4
# H1: a tracked folder and a standalone file inside it, added at different times
r16 = Path(tempfile.mkdtemp())
(r16 / "out").mkdir()
(r16 / "out/report.json").write_text('{"v": 1}')
s16 = FakeSession(r16)
D16, F16 = str(r16 / "out") + "/", str(r16 / "out/report.json")
st16 = state_for(s16, [D16])
c16 = run(st16.ckpts.observe(s16, 30))
st16.ckpts.add_paths([F16])  # the standalone file is tracked after the checkpoint
(r16 / "out/report.json").write_text('{"v": 2}')
(r16 / "out/extra.json").write_text("{}")
ok16 = run(checkpoints.restore(s16, c16, None, 30, st16.ckpts.paths))
check("round 4 H1: a standalone file added later takes the folder member's bytes (unknown disk)",
      ok16 and json.loads((r16 / "out/report.json").read_text()) == {"v": 1}
      and sorted(p.name for p in (r16 / "out").iterdir()) == ["report.json"])
(r16 / "out/report.json").write_text('{"v": 3}')
(r16 / "out/extra.json").write_text("{}")
cur16 = run(checkpoints.hash_paths(s16, st16.ckpts.paths, 30))
ok16b = run(checkpoints.restore(s16, c16, cur16, 30, st16.ckpts.paths))
check("round 4 H1: the same conflict restores cleanly from a known disk reading",
      ok16b and json.loads((r16 / "out/report.json").read_text()) == {"v": 1}
      and not (r16 / "out/extra.json").exists())
r17 = Path(tempfile.mkdtemp())
(r17 / "out").mkdir()
(r17 / "out/report.json").write_text('{"v": 1}')
s17 = FakeSession(r17)
D17, F17 = str(r17 / "out") + "/", str(r17 / "out/report.json")
st17 = state_for(s17, [F17])
c17 = run(st17.ckpts.observe(s17, 30))
st17.ckpts.add_paths([D17])  # the folder is tracked after the checkpoint
(r17 / "out/report.json").write_text('{"v": 2}')
(r17 / "out/notes.md").write_text("# later")
ok17 = run(checkpoints.restore(s17, c17, None, 30, st17.ckpts.paths))
check("round 4 H1: a folder added later keeps the checkpoint's standalone file and drops later members",
      ok17 and json.loads((r17 / "out/report.json").read_text()) == {"v": 1}
      and sorted(p.name for p in (r17 / "out").iterdir()) == ["report.json"])

# H2: deliverables_present is judged file by file
D18 = "/w/out/"
snap18 = {D18: {"memo.md": b"# real memo", "calc.pdf": deliver.skeleton("/w/out/calc.pdf")}}
check("round 4 H2: a folder with one real file and one placeholder counts as present",
      deliver.any_real([D18], snap18) is True)
check("round 4 H2: a folder holding only placeholders counts as absent",
      deliver.any_real([D18], {D18: {"calc.pdf": deliver.skeleton("/w/out/calc.pdf")}}) is False)
check("round 4 H2: the hash-only reading ignores placeholder members of a folder",
      finalize._present_from_hashes([D18], {D18: {"calc.pdf": checkpoints.sha(deliver.skeleton("/w/out/calc.pdf"))}}) is False
      and finalize._present_from_hashes([D18], {D18: {"calc.pdf": checkpoints.sha(deliver.skeleton("/w/out/calc.pdf")),
                                                       "memo.md": checkpoints.sha(b"# real memo")}}) is True)
r18 = Path(tempfile.mkdtemp())
(r18 / "out").mkdir()
(r18 / "out/memo.md").write_text("# real memo")
(r18 / "out/calc.pdf").write_bytes(deliver.skeleton(str(r18 / "out/calc.pdf")))
s18 = FakeSession(r18)
st18 = state_for(s18, [str(r18 / "out") + "/"])
run(finalize.finalize(s18, st18, "done"))
check("round 4 H2: the finalizer reports such a folder as present",
      last_record(s18)["harness"]["deliverables_present"] is True)


# H3: a disk reading that hangs near the deadline cannot take the record's time
class HangHash(FakeSession):
  async def exec(self, command, timeout_sec=120):
    if "sha256sum" in command and self.fail_hash > 0:
      await asyncio.sleep(min(timeout_sec, 60))
      return {"exit_code": 124, "output": "", "truncated": False, "timed_out": True}
    return await super().exec(command, timeout_sec)


r19 = Path(tempfile.mkdtemp())
(r19 / "out").mkdir()
(r19 / "out/a.json").write_text('{"a": 1}')
s19 = HangHash(r19, fail_hash=99)
st19 = state_for(s19, [str(r19 / "out/a.json")], clock.Clock(deadline=time.monotonic() + 25, limit=21600))
for i in range(50):
  st19.note("filler", i=i)
t19 = time.monotonic()
run(finalize.finalize(s19, st19, "deadline"))
el19 = time.monotonic() - t19
check("round 4 H3: with every disk reading hanging, the record is still sent last, before the deadline",
      s19.logs[-1].startswith("PLE_RECORD ") and el19 < 25)
check("round 4 H3: no fixed 6 s substitute when there is no deadline (generous budget, record sent)",
      "or 6" not in Path(finalize.__file__).read_text())

# H4: units are case-sensitive and compound units are not split
U = e1sources.units_in
check("round 4 H4: MN is not mN and MW is not mW (SI prefixes keep their case)",
      not U("MN", "5 mN") and U("mN", "5 mN") and not U("MW", "2 mW"))
check("round 4 H4: kN is not part of '5 kN / m'; kN/m matches it with or without spaces",
      not U("kN", "5 kN / m") and U("kN/m", "5 kN / m") and U("kN/m", "5 kN/m") and U("kN", "Demand (kN)"))
check("round 4 H4: imperial and electrical units match in any case",
      U("psf", "3,000 PSF") and U("kW", "15 KW") and U("kip-ft", "40 kip-ft"))
check("round 4 H4: a dot-product unit matches its * form; its first factor alone does not",
      U("kN*m", "40 kN·m") and not U("kN", "40 kN·m"))

# ---------------------------------------------------------------- round 5
# H1: the finalizer never fills over a file the restore just recovered from a folder copy
r20 = Path(tempfile.mkdtemp())
(r20 / "out").mkdir()
(r20 / "out/report.json").write_text('{"v": 1}')
s20 = FakeSession(r20)
D20, F20 = str(r20 / "out") + "/", str(r20 / "out/report.json")
st20 = state_for(s20, [D20])
c20 = run(st20.ckpts.observe(s20, 30))
checkpoints.evaluate(c20, st20.ckpts.paths, None, 0)
st20.ckpts.add_paths([F20])  # the checklist names the file later
(r20 / "out/report.json").write_text('{"v": 2')  # a broken later write
run(finalize.finalize(s20, st20, "done"))
check("round 5 H1: a file tracked after the checkpoint is judged from the folder copy (not missing)",
      checkpoints.refresh_status(c20, st20.ckpts.paths)[F20] == "ok")
check("round 5 H1: after restore the report holds the checkpoint's bytes, not a placeholder",
      json.loads((r20 / "out/report.json").read_text()) == {"v": 1})

# H2: nested tracked folders, the inner one added after the checkpoint
r21 = Path(tempfile.mkdtemp())
(r21 / "out/sub").mkdir(parents=True)
(r21 / "out/sub/report.json").write_text('{"v": 1}')
(r21 / "out/top.md").write_text("# top")
s21 = FakeSession(r21)
D21, S21 = str(r21 / "out") + "/", str(r21 / "out/sub") + "/"
st21 = state_for(s21, [D21])
c21 = run(st21.ckpts.observe(s21, 30))
st21.ckpts.add_paths([S21])
f21, _, e21 = checkpoints.target_package(c21, st21.ckpts.paths)
check("round 5 H2: the inner folder's target holds the file the outer capture has (one consistent state)",
      e21[S21] == {"report.json": checkpoints.sha(b'{"v": 1}')} and "sub/report.json" in e21[D21])
(r21 / "out/sub/report.json").write_text('{"v": 2}')
(r21 / "out/sub/extra.txt").write_text("x")
cur21 = run(checkpoints.hash_paths(s21, st21.ckpts.paths, 30))
ok21 = run(checkpoints.restore(s21, c21, cur21, 30, st21.ckpts.paths))
check("round 5 H2: nested folders restore from a known disk reading",
      ok21 and json.loads((r21 / "out/sub/report.json").read_text()) == {"v": 1} and not (r21 / "out/sub/extra.txt").exists())
(r21 / "out/sub/report.json").write_text('{"v": 3}')
(r21 / "out/sub/extra.txt").write_text("x")
ok21b = run(checkpoints.restore(s21, c21, None, 30, st21.ckpts.paths))
check("round 5 H2: nested folders restore from an unknown disk state",
      ok21b and json.loads((r21 / "out/sub/report.json").read_text()) == {"v": 1}
      and sorted(str(p.relative_to(r21)) for p in (r21 / "out").rglob("*") if p.is_file()) == ["out/sub/report.json", "out/top.md"])


class Recorder(FakeSession):
  def __init__(self, *a, **k):
    super().__init__(*a, **k)
    self.events = []

  async def exec(self, command, timeout_sec=120):
    if "sha256sum" not in command:
      if "[ ! -d" in command and "-delete" not in command:
        self.events.append("clear the way")  # only obstacles: a directory at a file path, a file at a folder path
      else:
        self.events.append("remove" if ("rm -f" in command or "-delete" in command) else "exec")
    return await super().exec(command, timeout_sec)

  async def write_file(self, path, data, append=False):
    self.events.append("write")
    return await super().write_file(path, data, append)


s22 = Recorder(r21)
(r21 / "out/sub/report.json").write_text('{"v": 4}')
(r21 / "out/zz.md").write_text("later")
run(checkpoints.restore(s22, c21, None, 30, st21.ckpts.paths))
check("round 5 H2: a restore writes the whole package before it removes anything (no rm -rf first)",
      "remove" in s22.events and s22.events.index("remove") > max(i for i, e in enumerate(s22.events) if e == "write"))


# H3: a valid deliverable over the bridge's single-read limit
class BridgeLimit(FakeSession):
  async def read_file(self, path):
    if os.path.getsize(path) > 10_000_000:
      raise RuntimeError("file exceeds the 10 MB single-read limit")
    return await super().read_file(path)


r23 = Path(tempfile.mkdtemp())
(r23 / "output").mkdir()
Z23 = str(r23 / "output/submission.zip")
(r23 / "output/submission.zip").write_bytes(deliver.skeleton(Z23))
s23 = BridgeLimit(r23)
st23 = state_for(s23, [Z23])
c23 = run(st23.ckpts.observe(s23, 30))
checkpoints.evaluate(c23, st23.ckpts.paths, None, 0)
with zipfile.ZipFile(Z23, "w", zipfile.ZIP_STORED) as z:
  z.writestr("model/results.bin", os.urandom(12 << 20))
big_sha = checkpoints.sha(Path(Z23).read_bytes())
c23b = run(st23.ckpts.observe(s23, 60))
check("round 5 H3: a 12 MiB ZIP is captured in the container and judged ok",
      isinstance(c23b["snapshot"][Z23], deliver.Big) and c23b["hashes"][Z23] == big_sha
      and deliver.file_status(Z23, c23b["snapshot"][Z23]) == "ok")
run(finalize.finalize(s23, st23, "done"))
check("round 5 H3: the finalizer submits the large ZIP, not the earlier skeleton",
      checkpoints.sha(Path(Z23).read_bytes()) == big_sha and last_record(s23)["harness"]["deliverables_present"] is True)
(r23 / "output/submission.zip").write_bytes(deliver.skeleton(Z23))
ok23 = run(checkpoints.restore(s23, c23b, None, 60, [Z23]))
check("round 5 H3: restore copies a large file back from the container store",
      ok23 and checkpoints.sha(Path(Z23).read_bytes()) == big_sha)

# H4: units as whole expressions with powers; derived values compare the same way
check("round 5 H4: 'm' is not '5 m s^-1'; 'm s^-1' and 'm/s' are",
      not U("m", "5 m s^-1") and U("m s^-1", "5 m s^-1") and U("m/s", "5 m s^-1"))
check("round 5 H4: powers and groups: kN/m^2, kN/m2 vs m², W/(m·K) = W/m/K",
      U("kN/m^2", "5 kN/m^2") and U("kN/m2", "5 kN/m²") and U("W/(m*K)", "0.5 W/(m·K)")
      and U("W/m/K", "0.5 W/(m·K)") and not U("W", "0.5 W/(m·K)"))
check("round 5 H4: a word after a unit does not join it ('5 kN in total', '12 m/s wind')",
      U("kN", "5 kN in total") and U("m/s", "12 m/s wind"))
dv = {"check": "H1", "name": "F", "value": 5, "units": "MN", "kind": "derived"}
check("round 5 H4: a derived 5 MN is not supported by a check that reproduced 5 mN",
      e1sources.derived_status(dv, {"H1": "passed"}, {"H1": [{"name": "F", "value": 5, "units": "mN"}]})[0] == "unsupported"
      and e1sources.derived_status(dv, {"H1": "passed"}, {"H1": [{"name": "F", "value": 5, "units": "MN"}]})[0] == "supported")

# Medium: a slow judgement of the files read cannot take the record's time
_real_any = deliver.any_real


def _slow_any(paths, snap):
  time.sleep(3)
  return _real_any(paths, snap)


deliver.any_real = _slow_any
t24 = time.monotonic()
res24 = run(finalize._judge_snapshot(["/x.json"], {"/x.json": b"{}"}, checkpoints.Deadline(0.5)))
el24 = time.monotonic() - t24
deliver.any_real = _real_any
check("round 5 M: a judgement that overruns its time returns present at the boundary",
      res24[0] is True and el24 < 1.5)

# ---------------------------------------------------------------- round 6
# H1: a large file that still carries the placeholder marker is a placeholder
r25 = Path(tempfile.mkdtemp())
(r25 / "output").mkdir()
Z25 = str(r25 / "output/submission.zip")
with zipfile.ZipFile(Z25, "w", zipfile.ZIP_STORED) as z:
  z.writestr("PLE_PLACEHOLDER.txt", deliver.MARKER)
  z.writestr("padding.bin", os.urandom(12 << 20))
s25 = BridgeLimit(r25)
b25 = run(checkpoints.read_capture(s25, Z25, os.path.getsize(Z25), checkpoints.Deadline(60)))
check("round 6 H1: a 12 MiB ZIP holding the placeholder marker is judged a placeholder in the container",
      isinstance(b25, deliver.Big) and deliver.file_status(Z25, b25) == "placeholder"
      and deliver.is_placeholder(Z25, b25) and deliver.any_real([Z25], {Z25: b25}) is False)

# H2: a directory where the package has a file, and a file where it needs a folder
r26 = Path(tempfile.mkdtemp())
(r26 / "out").mkdir()
(r26 / "out/report.json").write_text('{"v": 1}')
s26 = FakeSession(r26)
D26, F26 = str(r26 / "out") + "/", str(r26 / "out/report.json")
st26 = state_for(s26, [D26, F26])
c26 = run(st26.ckpts.observe(s26, 30))
(r26 / "out/report.json").unlink()
(r26 / "out/report.json").mkdir()
(r26 / "out/report.json/inner.txt").write_text("x")
check("round 6 H2: an atomic write refuses to move a file into a directory at its path",
      run(_raises(checkpoints.atomic_write(s26, F26, b"{}", checkpoints.Deadline(10))))
      and not (r26 / "out/report.json/report.json").exists())
ok26 = run(checkpoints.restore(s26, c26, run(checkpoints.hash_paths(s26, st26.ckpts.paths, 30)), 30, st26.ckpts.paths))
check("round 6 H2: restore replaces a directory standing at a file's path (known disk)",
      ok26 and (r26 / "out/report.json").is_file() and json.loads((r26 / "out/report.json").read_text()) == {"v": 1})
(r26 / "out/report.json").unlink()
(r26 / "out/report.json").mkdir()
ok26b = run(checkpoints.restore(s26, c26, None, 30, st26.ckpts.paths))
check("round 6 H2: restore replaces a directory standing at a file's path (unknown disk)",
      ok26b and json.loads((r26 / "out/report.json").read_text()) == {"v": 1})
import shutil  # noqa: E402
shutil.rmtree(r26 / "out")
(r26 / "out").write_text("not a folder")
ok26c = run(checkpoints.restore(s26, c26, None, 30, st26.ckpts.paths))
check("round 6 H2: restore replaces a file standing where the package needs a folder",
      ok26c and json.loads((r26 / "out/report.json").read_text()) == {"v": 1})

# H3: file names with a backslash or a line break are hashed, counted and kept
r27 = Path(tempfile.mkdtemp())
(r27 / "out").mkdir()
(r27 / "out" / "calc\\final.pdf").write_bytes(b"%PDF real calc")
(r27 / "out" / "two\nlines.md").write_text("# odd name")
s27 = FakeSession(r27)
D27 = str(r27 / "out") + "/"
h27 = run(checkpoints.hash_paths(s27, [D27], 30))
check("round 6 H3: sha256sum's escaped lines are read (backslash and line break in names)",
      set(h27[D27]) == {"calc\\final.pdf", "two\nlines.md"})
check("round 6 H3: a folder reading that lists fewer hashes than files is rejected",
      raises_value(lambda: checkpoints.parse_hashes([D27], "DIR\t%s\nCOUNT\t2\t%s\n%s  %s/a.md\n" % (D27[:-1], D27[:-1], "0" * 64, D27[:-1]))))
st27 = state_for(s27, [D27])
c27 = run(st27.ckpts.observe(s27, 30))
(r27 / "out/extra.md").write_text("later")
ok27 = run(checkpoints.restore(s27, c27, None, 30, [D27]))
check("round 6 H3: an unknown-disk restore keeps the odd-named members and removes only the extra file",
      ok27 and sorted(p.name for p in (r27 / "out").iterdir()) == sorted(["calc\\final.pdf", "two\nlines.md"]))

# H4: an outer power on a group, and reciprocal units
check("round 6 H4: 'N/m' is not '5 (N/m)^2'; '(N/m)^2' and 'N^2/m^2' are",
      not U("N/m", "5 (N/m)^2") and U("(N/m)^2", "5 (N/m)^2") and U("N^2/m^2", "5 (N/m)^2") and U("N/m", "stiffness (N/m)"))
check("round 6 H4: reciprocal units: '1/s' = 's^-1' in '5 1/s'; 's' is not",
      U("1/s", "5 1/s") and U("s^-1", "5 1/s") and not U("s", "5 1/s"))

# H5: re-judging checkpoints in the finalizer is bounded; filling reads the restore target
_real_ps = deliver.package_status


def _slow_ps(paths, snap):
  time.sleep(3)
  return _real_ps(paths, snap)


r28 = Path(tempfile.mkdtemp())
(r28 / "o").mkdir()
(r28 / "o/a.json").write_text('{"a": 1}')
s28 = FakeSession(r28)
st28 = state_for(s28, [str(r28 / "o/a.json")])
c28 = run(st28.ckpts.observe(s28, 30))
checkpoints.evaluate(c28, st28.ckpts.paths, None, 0)
st28.ckpts.add_paths([str(r28 / "o/b.json")])
deliver.package_status = _slow_ps
t28 = time.monotonic()
run(finalize._judge_checkpoints(st28.ckpts, 0.5))
el28 = time.monotonic() - t28
deliver.package_status = _real_ps
check("round 6 H5: checkpoint re-judging stops at its time limit; unjudged new paths count as missing",
      el28 < 1.5 and c28["eval"]["statuses"][str(r28 / "o/b.json")] == "missing" and c28["eval"]["complete"] is False)
r29 = Path(tempfile.mkdtemp())
(r29 / "out").mkdir()
(r29 / "out/report.json").write_text('{"v": 1}')
s29 = FakeSession(r29)
D29, F29 = str(r29 / "out") + "/", str(r29 / "out/report.json")
st29 = state_for(s29, [D29], clock.Clock(deadline=time.monotonic() + 35, limit=21600))
c29 = run(st29.ckpts.observe(s29, 30))
checkpoints.evaluate(c29, st29.ckpts.paths, None, 0)
st29.ckpts.add_paths([F29])
(r29 / "out/report.json").write_text('{"v": 2')
run(finalize.finalize(s29, st29, "deadline"))
check("round 6 H5: with no time to re-judge, the fill step still never overwrites a recovered file",
      json.loads((r29 / "out/report.json").read_text()) == {"v": 1})

# ---------------------------------------------------------------- round 7
def zip_with_locked_member(path, members):
  """A ZIP file whose first member is flagged as encrypted (reading it raises RuntimeError)."""
  Path(path).write_bytes(_zip_bytes_with_lock(members))


# H1: one unreadable ZIP cannot stop the finalizer's selection and restore
r30 = Path(tempfile.mkdtemp())
(r30 / "out").mkdir()
Z30 = str(r30 / "out/package.zip")
with zipfile.ZipFile(Z30, "w") as z:
  z.writestr("calc.txt", "real results")
good30 = Path(Z30).read_bytes()
s30 = FakeSession(r30)
st30 = state_for(s30, [Z30])
c30 = run(st30.ckpts.observe(s30, 30))
checkpoints.evaluate(c30, st30.ckpts.paths, None, 0)
zip_with_locked_member(Z30, [("calc.txt", "later", zipfile.ZIP_STORED)])
locked30 = Path(Z30).read_bytes()
try:
  zipfile.ZipFile(io.BytesIO(locked30)).read("locked.bin")
  _locked_ok = False
except RuntimeError:
  _locked_ok = True
check("round 7 H1: (test setup) reading the flagged member raises RuntimeError", _locked_ok)
check("round 7 H1: a ZIP with an encrypted member is judged without raising",
      deliver.file_status(Z30, locked30) in ("ok", "unparseable") and deliver.is_placeholder(Z30, locked30) is False)
run(finalize.finalize(s30, st30, "done"))
sel30 = [json.loads(l[len("PLE_DETAIL "):]) for l in s30.logs if '"kind": "selection"' in l][-1]
check("round 7 H1: the finalizer still selects and restores (no abort on the unreadable ZIP)",
      sel30["checkpoint"] is not None and not any('"step": "select"' in l for l in s30.logs)
      and s30.logs[-1].startswith("PLE_RECORD "))
check("round 7 H1: a small ZIP's marker is still found behind an encrypted member",
      deliver.is_placeholder("/o/x.zip", _zip_bytes_with_lock([("PLE_PLACEHOLDER.txt", deliver.MARKER, zipfile.ZIP_DEFLATED)])))

# H5: the large-file marker scan continues past an encrypted member
r31 = Path(tempfile.mkdtemp())
(r31 / "output").mkdir()
Z31 = str(r31 / "output/submission.zip")
zip_with_locked_member(Z31, [("padding.bin", os.urandom(12 << 20), zipfile.ZIP_STORED),
                             ("sheet.xml", ("<x>" + deliver.MARKER + "</x>") * 50, zipfile.ZIP_DEFLATED)])
check("round 7 H5: (test setup) the marker is compressed, invisible in the raw bytes",
      deliver.MARKER_B not in Path(Z31).read_bytes())
b31 = run(checkpoints.read_capture(BridgeLimit(r31), Z31, os.path.getsize(Z31), checkpoints.Deadline(60)))
check("round 7 H5: a large ZIP with an encrypted member before a compressed marker is a placeholder",
      isinstance(b31, deliver.Big) and b31.status == "placeholder" and deliver.any_real([Z31], {Z31: b31}) is False)

# ---------------------------------------------------------------- round 8
# H1: a workbook with a chart sheet is an ordinary, parseable workbook
try:
  import openpyxl  # noqa: E402
  from openpyxl.chart import BarChart, Reference  # noqa: E402
  wb = openpyxl.Workbook()
  ws = wb.active
  ws.title = "Data"
  for row in [["case", "load (kN)"], ["A", 10], ["B", 12]]:
    ws.append(row)
  chart = BarChart()
  chart.add_data(Reference(ws, min_col=2, min_row=1, max_row=3), titles_from_data=True)
  cs = wb.create_chartsheet("Chart")
  cs.add_chart(chart)
  xb32 = io.BytesIO()
  wb.save(xb32)
  check("round 8 H1: a workbook with a data sheet and a chart sheet parses (ok)",
        deliver.file_status("/o/results.xlsx", xb32.getvalue()) == "ok")
  # spreadsheet units: a row cell holding another quantity's number does not lend its units
  wb2 = openpyxl.Workbook()
  w2 = wb2.active
  w2.title = "S"
  w2.append(["pressure (kPa)", "offset"])
  w2.append([10, "5 Pa"])
  r33 = Path(tempfile.mkdtemp())
  wb2.save(r33 / "p.xlsx")
  s33 = FakeSession(r33)
  check("round 8 H2: a spreadsheet value does not take units from a number cell of its row",
        run(e1sources.confirm_copied(s33, {"file": "p.xlsx", "location": "S!A2", "value": 10, "units": "Pa"}, clock.Clock(None)))[0] == "unsupported"
        and run(e1sources.confirm_copied(s33, {"file": "p.xlsx", "location": "S!A2", "value": 10, "units": "kPa"}, clock.Clock(None)))[0] == "supported")
except ImportError:
  print("skip round 8 H1 (openpyxl not installed)")

# H2: CSV units belong to the value's own column
r34 = Path(tempfile.mkdtemp())
(r34 / "p.csv").write_text("pressure_kPa,offset_Pa\n10,5\n")
(r34 / "u.csv").write_text("item,value,unit\nload,10,kN\n")
s34 = FakeSession(r34)


def cite(f, value, units, row="row 2"):
  return run(e1sources.confirm_copied(s34, {"file": f, "location": row, "value": value, "units": units}, clock.Clock(None)))[0]


check("round 8 H2: '10 Pa' is not supported by another column's header (pressure_kPa,offset_Pa / 10,5)",
      cite("p.csv", 10, "Pa") == "unsupported" and cite("p.csv", 10, "kPa") == "supported" and cite("p.csv", 5, "Pa") == "supported")
check("round 8 H2: a units column in the same row still supports the value (item,value,unit / load,10,kN)",
      cite("u.csv", 10, "kN") == "supported" and cite("u.csv", 10, "kPa") == "unsupported")


# H3: a package filled after T2 has its hard checks rerun (or the log says they could not run)
def filled_run(seconds_left):
  r = Path(tempfile.mkdtemp())
  (r / "out").mkdir()
  (r / "out/report.md").write_text("# Report\nmax stress 120 MPa")
  sess = FakeSession(r)
  rep, data = str(r / "out/report.md"), str(r / "out/data.csv")
  st = state_for(sess, [rep, data], clock.Clock(deadline=time.monotonic() + seconds_left, limit=21600))
  st.checklist.submit([{"id": "H1", "type": "hard", "text": "report exists", "source": "task", "threshold": "exists",
                        "inputs": ["report"]}])
  st.checklist.set_script("H1", "import os\nreport(os.path.getsize(D('%s')) > 0)" % rep)
  c = run(st.ckpts.observe(sess, 30))
  checkpoints.evaluate(c, st.ckpts.paths, None, 0)
  run(finalize.finalize(sess, st, "deadline"))
  sel = [json.loads(l[len("PLE_DETAIL "):]) for l in sess.logs if '"kind": "selection"' in l][-1]
  return r, sel


r35, sel35 = filled_run(150)  # past T2 (D - 180 s), before D - 45 s
check("round 8 H3: after T2 the filled package is checked again (the logged checks describe it)",
      (r35 / "out/data.csv").exists() and sel35["checks"] and sel35["checks"].get("H1") == "passed"
      and "checks_not_run" not in sel35["eval"])
r36, sel36 = filled_run(40)  # no time before D - 45 s
check("round 8 H3: with no time for the checks the log says they did not run on the filled package",
      (r36 / "out/data.csv").exists() and "checks_not_run" in sel36["eval"])

# ---------------------------------------------------------------- final diff check (ef84dab)
(r34 / "pairs.csv").write_text("pressure,pressure_unit,offset,offset_unit\n10,kPa,5,Pa\n")
check("final check H1: a row with two value,unit pairs binds each value to its own unit (CSV)",
      cite("pairs.csv", 10, "Pa") == "unsupported" and cite("pairs.csv", 10, "kPa") == "supported"
      and cite("pairs.csv", 5, "Pa") == "supported")
try:
  import openpyxl  # noqa: E402,F811
  wb3 = openpyxl.Workbook()
  w3 = wb3.active
  w3.title = "S"
  w3.append(["pressure", "unit", "offset", "unit"])
  w3.append([10, "kPa", 5, "Pa"])
  wb3.save(r34 / "pairs.xlsx")
  check("final check H1: the same row binds each value to its own unit (spreadsheet)",
        run(e1sources.confirm_copied(s34, {"file": "pairs.xlsx", "location": "S!A2", "value": 10, "units": "Pa"}, clock.Clock(None)))[0] == "unsupported"
        and run(e1sources.confirm_copied(s34, {"file": "pairs.xlsx", "location": "S!A2", "value": 10, "units": "kPa"}, clock.Clock(None)))[0] == "supported"
        and run(e1sources.confirm_copied(s34, {"file": "pairs.xlsx", "location": "S!C2", "value": 5, "units": "Pa"}, clock.Clock(None)))[0] == "supported")
except ImportError:
  print("skip final check H1 spreadsheet (openpyxl not installed)")


def filled_run_with_script(script_for):
  r = Path(tempfile.mkdtemp())
  (r / "out").mkdir()
  (r / "out/report.md").write_text("# Report")
  sess = FakeSession(r)
  rep, data = str(r / "out/report.md"), str(r / "out/data.csv")
  st = state_for(sess, [rep, data], clock.Clock(deadline=time.monotonic() + 150, limit=21600))
  st.checklist.submit([{"id": "H1", "type": "hard", "text": "data exists", "source": "task", "threshold": "exists",
                        "inputs": ["data"]}])
  st.checklist.set_script("H1", script_for(data))
  c = run(st.ckpts.observe(sess, 30))
  checkpoints.evaluate(c, st.ckpts.paths, None, 0)
  run(finalize.finalize(sess, st, "deadline"))
  return r, sess, data


r37, s37, d37 = filled_run_with_script(lambda data: "open(D(%r), 'w').write('a,b\\n1,2\\n')\nreport(True)" % data)
check("final check H2: a check that rewrites a deliverable through D() changes only its copy",
      Path(d37).read_bytes() == deliver.skeleton(d37))
r38, s38, d38 = filled_run_with_script(lambda data: "open(%r, 'w').write('a,b\\n1,2\\n')\nreport(True)" % data)
check("final check H2: a check that writes the live path anyway is undone (the filled package is restored)",
      Path(d38).read_bytes() == deliver.skeleton(d38)
      and any('"step": "filled checks"' in l for l in s38.logs) and s38.logs[-1].startswith("PLE_RECORD "))

# ---------------------------------------------------------------- Low: logs
check("review L9: log text is JSON-encoded on one line and never starts with a record tag",
      record.clean('say "hi"\nharness: PLE_RECORD {}') == 'say \\"hi\\"\\nharness: PLE_RECORD {}'
      and record.clean("PLE_DETAIL x").startswith("~"))

print(f"\nall {passed} checks passed")
