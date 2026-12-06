"""Finalization by code alone (E1 v1.4 section 2 items 1, 6, 7; C4; C7).

Runs on every stop (done, refusal limit, stall, cost, deadline, model error, crash,
cancellation) without a model call:
  1. missed writes: hash the deliverables once more and checkpoint any change (until T2);
  2. validate checkpoints under the latest checklist version, most recent first, until T2
     (a validation that could not run leaves the checkpoint's earlier evaluation);
  3. select among checkpoints validated under the latest version by the ranking rule; if
     none is, the ready fallback: the best checkpoint of the newest earlier version;
  4. restore exactly that package (rewriting every file when the disk state is unknown),
     verify by hash, retry once; only when it is not complete, fill missing deliverables
     with placeholders and re-check the final package;
  5. judge the package on disk, send PLE_DETAIL lines, then the PLE_RECORD line last.
Steps 4-5 run after T2 only within the time left before the deadline minus a margin.
On cancellation by the evaluator the session refuses every container request (taskbridge
raises Cancelled; only log messages still go through), so nothing is restored or read:
deliverables_present comes from the last reading if nothing ran since it, else it is true
(not shown absent), and the record is sent. The cutoffs make the harness finish before the
deadline, so this happens only if the evaluator stops a run early.
Details share one time budget that always leaves time for the record.

`deliverables_present` (C4): false only when the harness saw that no required deliverable
exists at its path (absent, or only a placeholder). If the disk could not be read at the
end it is true ("not shown absent"), so a missing reading can never create a zero.
"""

import asyncio
import copy
import threading

from . import checkpoints, checklist, checks, deliver, gate, record, sources


class RunState:
  def __init__(self, clock, meter, ckpts):
    self.clock, self.meter, self.ckpts = clock, meter, ckpts
    self.checklist = checklist.Checklist()
    self.runner = checks.Runner()
    self.confirmer = sources.Confirmer()
    self.gate_history = []
    self.refusals = 0
    self.stop_reason = "running"
    self.rounds = 0
    self.cancelled = False
    self.crash_text = ""  # logged by the finalizer (never between a crash and the finalizer)
    self.details = []  # dicts sent as PLE_DETAIL lines at the end
    self.final_message = ""
    self.finalized = False

  @property
  def checklist_version(self):
    return self.checklist.version

  @property
  def checklist_changes(self):
    return self.checklist.changes()

  def note(self, kind, **fields):
    self.details.append({"kind": kind, **fields})


def is_cancelled(session, state):
  flag = getattr(session, "cancelled", None)
  return state.cancelled or bool(flag is not None and hasattr(flag, "is_set") and flag.is_set())


def select_final(items, version):
  """(checkpoint, how): among those validated under `version`; else the ready fallback."""
  current = [c for c in items if c.get("eval") and c["eval"].get("version") == version]
  if current:
    return checkpoints.select(current), "latest version"
  earlier = [c for c in items if c.get("eval") and c["eval"].get("version") is not None]
  if earlier:
    best_v = max(c["eval"]["version"] for c in earlier)
    return checkpoints.select([c for c in earlier if c["eval"]["version"] == best_v]), "ready fallback"
  return checkpoints.select([c for c in items if c.get("eval")]), "code-only"


async def _safe(state, step, coro):
  try:
    return await coro
  except asyncio.CancelledError:
    state.cancelled = True
    state.note("finalize_error", step=step, error="cancelled")
    return None
  except Exception as exc:  # pylint: disable=broad-exception-caught
    state.note("finalize_error", step=step, error=f"{type(exc).__name__}: {exc}"[:300])
    return None


RECORD_RESERVE = 8  # the record starts no later than D - 8 s and gets up to 5 s
DISK_MARGIN = RECORD_RESERVE + 5  # the final disk reading ends by D - 13 s


def _present_from_hashes(paths, hashes):
  """Hash-only reading, file by file: a file exists that is not byte-identical to the
  harness's placeholder for its path."""
  for p in paths:
    h = hashes.get(p)
    if p.endswith("/"):
      base = p.rstrip("/") + "/"
      if isinstance(h, dict) and any(rel != deliver.DIR_MARKER_FILE and fh != checkpoints.sha(deliver.skeleton(base + rel))
                                     for rel, fh in h.items()):
        return True
    elif h is not None and h != checkpoints.sha(deliver.skeleton(p)):
      return True
  return False


async def _in_daemon_thread(fn, *args):
  """Run fn(*args) in a daemon thread: a call that overruns its timeout is abandoned and
  holds up nothing (the default executor would be waited for when the event loop closes)."""
  loop = asyncio.get_running_loop()
  fut = loop.create_future()

  def work():
    try:
      res, err = fn(*args), None
    except BaseException as exc:  # pylint: disable=broad-exception-caught
      res, err = None, exc

    def done():
      if not fut.done():
        fut.set_exception(err) if err is not None else fut.set_result(res)
    try:
      loop.call_soon_threadsafe(done)
    except RuntimeError:  # the loop has closed: nobody is waiting
      pass

  threading.Thread(target=work, daemon=True).start()
  return await fut


def _post_fill_clock(clk):
  """The clock for rerunning checks on a filled package: validation may continue until
  D - 45 s (D - half the T2 reserve on short limits, never later than D - 20 s)."""
  if clk.deadline is None:
    return clk
  fclk = copy.copy(clk)
  fclk.t2_before = max(DISK_MARGIN + 7, min(45, clk.t2_before / 2))
  return fclk


def _statuses_newest_first(items, paths, out):
  for c in reversed(items):
    try:
      out[c["id"]] = deliver.package_status(paths, checkpoints.view(c, paths))
    except Exception:  # pylint: disable=broad-exception-caught  (that checkpoint keeps its earlier statuses)
      continue


async def _judge_checkpoints(ck, t):
  """Statuses of every checkpoint over the current paths, in a daemon thread for at most
  `t` seconds. A checkpoint not judged in time keeps its earlier statuses, and any path
  those do not cover counts as missing (it can only lose completeness, never gain it)."""
  done = {}
  if t:
    try:
      await asyncio.wait_for(_in_daemon_thread(_statuses_newest_first, list(ck.items), list(ck.paths), done), t)
    except asyncio.TimeoutError:
      pass
  done = dict(done)  # what the thread finished; it may keep running, unobserved
  for c in ck.items:
    st = done.get(c["id"])
    if c.get("eval") is None:
      c["eval"] = {"hard_passed": 0, "shortfall": 0.0, "soft_passed": 0, "version": None}
    if st is None:
      old = c["eval"].get("statuses") or {}
      st = {p: old.get(p, "missing") for p in ck.paths}
    c["eval"].update({"statuses": st, "complete": all(v == "ok" for v in st.values()),
                      "n_ok": sum(v == "ok" for v in st.values())})


async def _judge_snapshot(paths, snap, dl):
  """(present, statuses) for a reading, judged in a worker thread within `dl`: parsing a
  large or heavily compressed file never runs past the disk-reading boundary into the
  record's time. A judgement that does not finish in time reports present (C4)."""
  left = dl.left()
  if left < 0.2:
    return True, "no time to judge the files read"
  try:
    present = await asyncio.wait_for(_in_daemon_thread(deliver.any_real, paths, snap), left)
  except asyncio.TimeoutError:
    return True, "the file judgement did not finish in time"
  try:
    st = await asyncio.wait_for(_in_daemon_thread(deliver.package_status, paths, snap), max(0.1, dl.left()))
  except asyncio.TimeoutError:
    st = "statuses not computed in time"
  return present, st


async def _judge_disk(session, state, t):
  """(deliverables_present, how it was judged) from what is on disk now (module docstring)."""
  ck = state.ckpts
  if not ck.paths:
    return True, "no deliverable path is known"
  if is_cancelled(session, state):
    if ck.synced and ck.latest is not None:  # nothing ran since the last reading
      return await _judge_snapshot(ck.paths, ck.latest["snapshot"], checkpoints.Deadline(1.0))
    return True, "cancelled: the disk cannot be read"
  if t is None:
    return True, "no time to read the disk"
  dl = checkpoints.Deadline(t)  # the content reading and its fallback share this time
  try:
    new = await ck.observe(session, t, reason="submitted")  # None: the disk equals the latest
    return await _judge_snapshot(ck.paths, (new or ck.latest)["snapshot"], dl)
  except asyncio.CancelledError:
    state.cancelled = True
    return True, "cancelled while reading the disk"
  except Exception as exc:  # pylint: disable=broad-exception-caught
    state.note("finalize_error", step="observe submitted", error=f"{type(exc).__name__}: {exc}"[:300])
  if dl.left() < 1:
    return True, "no time left for a hash reading"
  try:
    hashes = await checkpoints.hash_paths(session, ck.paths, dl.left(), dl)
    return _present_from_hashes(ck.paths, hashes), "hash-only"
  except BaseException:  # pylint: disable=broad-exception-caught
    return True, "disk unreadable"


async def finalize(session, state, stop_reason):
  """Select, restore, record. Never raises; returns the final message."""
  if state.finalized:
    return state.final_message
  state.finalized = True
  if state.stop_reason == "running":
    state.stop_reason = stop_reason
  ck, clk = state.ckpts, state.clock
  chosen, how, present, disk = None, None, True, None
  try:
    if not is_cancelled(session, state):
      t = clk.validation_timeout(60)
      if t:  # 1. missed writes
        await _safe(state, "observe", ck.observe(session, t, reason="final hash"))
      # 2. validate newest first under the latest version, until T2
      v = state.checklist.version
      for c in reversed(ck.items):
        if state.cancelled or not clk.can_validate():
          break
        if c.get("eval") and c["eval"].get("version") == v:
          continue
        await _safe(state, f"validate {c['id']}", gate.validate(session, state, c, final=True))
      # deliverable statuses over every path tracked now, as a restore would leave them;
      # judged in a worker thread, newest first, within a bounded time (ends by D - 40 s)
      await _judge_checkpoints(ck, clk.submit_timeout(20, margin=40))
      # 3. select
      chosen, how = select_final(ck.items, v)
      # 4. restore exactly the chosen package over every tracked path, verify, retry once
      #    (the retry rewrites every file whatever the disk seems to hold)
      restored = False
      if chosen is not None and not state.cancelled:
        for attempt in (1, 2):
          t = clk.submit_timeout(60)
          if t is None or is_cancelled(session, state):
            break
          dl = checkpoints.Deadline(t)  # the hash and the restore share this attempt's time
          current = None
          if attempt == 1:
            current = await _safe(state, "hash before restore", checkpoints.hash_paths(session, ck.paths, t, dl))
          left = dl.left()
          if left < 2:
            continue
          restored = await _safe(state, f"restore {attempt}", checkpoints.restore(session, chosen, current, left, ck.paths)) is True
          ck.synced = False
          if restored:
            break
        if not restored:
          state.note("finalize_error", step="restore", error="the chosen package could not be verified on disk; "
                     "deliverables_present describes what is there")
        # fill only what the restored package itself lacks (read off the restore target, not
        # off stored statuses, so a file the restore recovered is never overwritten)
        t_files, t_folders, _ = checkpoints.target_package(chosen, ck.paths)
        lacking = [p for p in ck.paths if (t_folders.get(p) is None if p.endswith("/") else t_files.get(p) is None)]
        if lacking and clk.submit_timeout(60):
          t = clk.submit_timeout(60)
          dl = checkpoints.Deadline(t)
          for p in lacking:
            target = p.rstrip("/") + "/" + deliver.DIR_MARKER_FILE if p.endswith("/") else p
            data = deliver.MARKER if p.endswith("/") else deliver.skeleton(p)
            await _safe(state, f"fill {p}", checkpoints.atomic_write(session, target, data, dl))
          ck.synced = False
          t_obs = clk.submit_timeout(60)  # None: no time left before D - 20 s; the disk is judged below
          filled = await _safe(state, "observe filled", ck.observe(session, t_obs, reason="filled")) if t_obs else None
          if filled is not None:
            # §2: a filled package gets its existence, parse and applicable hard checks rerun.
            # This is the one check run allowed after T2 (filling happens after selection);
            # it ends by D - 45 s, only describes the submitted package and never changes the
            # selection. If it cannot run, the log says so.
            ev = await _safe(state, "validate filled",
                             gate.validate(session, state, filled, final=True, clock=_post_fill_clock(clk), on_copy=True))
            if filled.get("eval") is None:
              checkpoints.evaluate(filled, ck.paths, None, None)
            if ev is None:
              filled["eval"]["checks_not_run"] = "the checks could not run on the filled package before D - 45 s"
            chosen = filled
            # the checks ran on a copy; if anything still changed the package on disk, put the
            # filled package back (bounded like every restore), so what is submitted is what
            # was evaluated
            t_chk = clk.submit_timeout(30)
            if t_chk:
              dl = checkpoints.Deadline(t_chk)
              now = await _safe(state, "hash after filled checks", checkpoints.hash_paths(session, ck.paths, t_chk, dl))
              if now is not None and checkpoints._norm(now) != checkpoints._norm(filled["hashes"]) and dl.left() >= 2:
                state.note("finalize_error", step="filled checks", error="the package changed during the checks; restoring it")
                await _safe(state, "restore filled", checkpoints.restore(session, filled, now, dl.left(), ck.paths))
                ck.synced = False
    # 5. what is on disk now is what gets graded
    present, disk = await _judge_disk(session, state, clk.submit_timeout(30, margin=DISK_MARGIN))
  except BaseException as exc:  # pylint: disable=broad-exception-caught
    state.note("finalize_error", step="select", error=f"{type(exc).__name__}: {exc}"[:300])
    if isinstance(exc, asyncio.CancelledError):
      state.cancelled = True
  state.note("selection", how=how, checkpoint=None if chosen is None else chosen["id"], checkpoints=len(ck.items),
             eval=None if chosen is None else {k: x for k, x in chosen["eval"].items() if k not in ("checks", "values")},
             checks=None if chosen is None else chosen["eval"].get("checks"),
             disk=disk if isinstance(disk, (str, dict)) else None)
  # details end by D - 8 s; the record then gets up to 5 s, never past the deadline (on
  # cancellation only the record is sent: the grace period is a few seconds)
  cancelled = is_cancelled(session, state)
  to_d = clk.until_deadline()
  details_time = 0.0 if cancelled else (120.0 if to_d is None else max(0.0, min(120.0, to_d - RECORD_RESERVE)))
  record_time = 5.0 if to_d is None or cancelled else max(1.0, min(5.0, to_d - 1))
  budget = checkpoints.Deadline(details_time)
  lines = []
  if state.crash_text and not cancelled:
    lines.append(lambda: record.log(session, state.crash_text))
  if not cancelled:
    lines += [lambda d=d: record.detail(session, d) for d in state.details]
    lines += [lambda i=i: record.detail(session, {"kind": "checklist_item", "version": state.checklist.version, **i})
              for i in state.checklist.items.values()]
    lines += [lambda a=a: record.detail(session, {"kind": "call", **a}) for a in state.meter.audit]
  try:
    for send in lines:
      if budget.left() < 0.5:
        break
      await budget.call(send())
  except BaseException:  # pylint: disable=broad-exception-caught
    pass
  try:
    await asyncio.wait_for(record.send_record(session, ledger=state.meter.ledger(), refusals=state.refusals,
                                              stop_reason=state.stop_reason, deliverables_present=present,
                                              checklist_changes=state.checklist_changes, rounds=state.rounds),
                           record_time)
  except BaseException:  # pylint: disable=broad-exception-caught
    pass
  if not state.final_message:
    state.final_message = summary(ck.paths, chosen)
  return state.final_message


def summary(paths, chosen):
  """A code-written final message when the model wrote none: facts only, no claims."""
  lines = ["Submitted package (selected by the harness):"]
  st = (chosen or {}).get("eval", {}).get("statuses", {}) if chosen else {}
  for p in paths:
    lines.append(f"- {p}: {st.get(p, 'unknown')}")
  return "\n".join(lines)
