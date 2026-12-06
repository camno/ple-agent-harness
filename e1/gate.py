"""Validation of checkpoints and the feasibility-first completion gate (E1 v1.4 section 2
items 6 and 7).

validate(): a checkpoint is evaluated by code under the current checklist version: its
deliverables (exists, parses, not a placeholder) and every check, run against that package
(on disk when the disk holds it, otherwise a copy under /tmp/ple_eval/). The checkpoint
keeps the version it was validated under.

assess(): what is still open on the package on disk now: deliverables not ok, hard items
failed or unchecked (a hard item without a check is unchecked), decisive values not
supported, or no checklist at all.

on_done(): the model replied without a tool call. If nothing is open, the run ends. If
something is open, the reply is refused and the open items go back to the model, at most
3 times; a 4th attempt with open items stops the run. Stall stop: two consecutive gate
rounds with the same non-empty set of failed hard IDs and a summed shortfall that fell by
less than 10%. Every stop leads to the code-only finalizer.
"""

from . import checkpoints, checks, deliver

MAX_REFUSALS = 3
STALL_DROP = 0.10


async def validate(session, state, ck, final=False, clock=None, on_copy=False):
  """Evaluates `ck` under the current checklist version and returns its eval, or None
  when the checks could not all run (no time, no results): the checkpoint then keeps its
  earlier evaluation and version, so it never displaces a validated ready fallback."""
  cl = state.checklist
  scripts = dict(cl.scripts)
  # checks run on the disk itself only when the disk is known to hold this package: right
  # after a successful observation, with no harness write since; otherwise on a copy
  # (on_copy forces a copy: the post-fill rerun must never touch the submitted package)
  on_disk = (not on_copy and state.ckpts.synced and state.ckpts.latest is not None
             and ck["hashes"] == state.ckpts.latest["hashes"])

  async def root_fn(dl):
    return "" if on_disk else await state.runner.materialize(session, ck, dl)

  version = cl.version  # the version the checks below belong to
  statuses, ran = await state.runner.run(session, scripts, root_fn, clock or state.clock, final=final)
  if not ran:
    if ck.get("eval") is None:
      checkpoints.evaluate(ck, state.ckpts.paths, None, None)  # code-only, never outranks a validated one
    return None
  hard, shortfall, soft, view = checks.summarize(cl, statuses)
  ev = checkpoints.evaluate(ck, state.ckpts.paths, lambda _snap: (hard, shortfall, soft), version)
  ev["checks"] = view
  ev["case_counts"] = {i: statuses[i]["cases"] for i in statuses}
  ev["values"] = {i: statuses[i]["values"] for i in statuses if statuses[i]["values"]}
  return ev


async def assess(session, state):
  """Open items on the package on disk now (also validates the current checkpoint)."""
  t = state.clock.timeout(60)
  if t is not None:
    ck = await state.ckpts.observe(session, t, reason="gate") or state.ckpts.latest
  else:
    ck = state.ckpts.latest
  ev = await validate(session, state, ck)
  cl = state.checklist
  opened = []
  if ev is None:  # the checks could not run: nothing can count as resolved
    ev = dict(ck.get("eval") or checkpoints.evaluate(ck, state.ckpts.paths, None, None))
    ev["checks"] = {}
    ev["values"] = {}
    opened.append("checks could not be run (no time left or no results); nothing is confirmed")
  values = await state.confirmer.statuses(session, cl, ev.get("checks", {}), ev.get("values", {}), state.clock)
  if not cl.version:
    opened.append("no checklist yet: call checklist_submit with every requirement")
  for p, s in ev["statuses"].items():
    if s != "ok":
      opened.append(f"deliverable {p}: {s}")
  failed = {}
  for item in cl.of_type("hard"):
    st = ev["checks"].get(item["id"], "unchecked")
    if item["id"] not in cl.scripts:
      opened.append(f"hard {item['id']}: unchecked (no check yet; call check_set)")
    elif st != "passed":
      opened.append(f"hard {item['id']}: {st}")
    if st == "failed":
      failed[item["id"]] = True
  for name, (st, why) in values.items():
    if st != "supported":
      opened.append(f"value {name}: {st} ({why})")
  return {"open": opened, "failed": sorted(failed), "shortfall": ev.get("shortfall", 0.0), "eval": ev,
          "values": {k: v[0] for k, v in values.items()}, "version": cl.version}


def stalled(history):
  """Two consecutive gate rounds: same non-empty failed set, and the summed shortfall fell
  by less than 10% (v1.4). A drop of exactly 10% is not a stall; a shortfall that stays 0
  (or rises from 0) did not fall at all, so it is."""
  if len(history) < 2:
    return False
  a, b = history[-2], history[-1]
  if not b["failed"] or a["failed"] != b["failed"]:
    return False
  prev, now = a["shortfall"], b["shortfall"]
  if prev <= 0:
    return True
  return (prev - now) < STALL_DROP * prev - 1e-12


def refusal_message(result, refusals):
  lines = [f"The harness cannot accept the finish yet (refusal {refusals} of {MAX_REFUSALS}). Open items:"]
  lines += [f"- {x[:300]}" for x in result["open"][:40]]
  if len(result["open"]) > 40:
    lines.append(f"- ... and {len(result['open']) - 40} more")
  lines.append("Fix failed hard items first, before any cost or quality optimization. To change a requirement "
               "or replace a check, use checklist_change or check_set with a reason and a source. Reply "
               "without a tool call when everything is resolved.")
  return "\n".join(lines)


async def on_done(session, state):
  """Returns None to accept the finish, a refusal message to send back, or raises the
  stop reason as a string via the returned tuple ('stop', reason)."""
  result = await assess(session, state)
  state.gate_history.append({"failed": result["failed"], "shortfall": result["shortfall"],
                             "open": len(result["open"]), "version": result["version"]})
  state.note("gate", round=len(state.gate_history), open=[x[:200] for x in result["open"][:60]], failed=result["failed"],
             shortfall=result["shortfall"], values=result["values"], version=result["version"])
  if not result["open"]:
    return None
  if stalled(state.gate_history):
    return ("stop", "stall")
  if state.refusals >= MAX_REFUSALS:
    return ("stop", "refusal limit")
  state.refusals += 1
  return refusal_message(result, state.refusals)


def deliverable_paths_from_checklist(cl, base, outside=None, workdir=None, instruction=""):
  """Deliverable item paths (deliver.resolve: a relative path is read from the working
  directory when that lands in the task folder, else from the task folder). Tracked: paths
  inside the task folder, and paths outside it that the instruction names verbatim (a task
  may ask for a file elsewhere). Anything else, and temporary paths, is not tracked (E2)
  and is listed in `outside` when given."""
  out = []
  for item in cl.of_type("deliverable"):
    p = deliver.resolve(item["path"], workdir or base, base)
    if not p:
      continue
    ok = deliver.inside(p, base) or (p.rstrip("/") in (instruction or ""))
    if not ok or deliver.is_temp(p, base):
      if outside is not None and p not in outside:
        outside.append(p)
      continue
    if p not in out:
      out.append(p)
  return out
