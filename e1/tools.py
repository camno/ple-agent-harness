"""The six E1 tools the model uses for the checklist, checks, decisive values and
conclusions. Handlers return text for the model; errors explain what to fix."""

import json

from . import checklist as cl_mod
from . import deliver, gate

TOOLS = [
    {"type": "function", "function": {
        "name": "checklist_submit",
        "description": "Build the requirements checklist once, at the start, after reading the task and its inputs. "
                       "Every requirement becomes an item: hard (a limit or must-meet condition; give threshold and "
                       "the cited inputs), soft (a preference or quality aim), or deliverable (a file or folder to hand "
                       "in; give its path). Cite each item's source: file and page, sheet and cell, or clause.",
        "parameters": {"type": "object", "properties": {"items": {"type": "array", "items": {
            "type": "object", "properties": {
                "id": {"type": "string", "description": "short stable id, e.g. H1, S2, D1"},
                "type": {"type": "string", "enum": ["hard", "soft", "deliverable"]},
                "text": {"type": "string", "description": "the requirement in a sentence"},
                "source": {"type": "string", "description": "where it is stated: file and page, sheet and cell, or clause"},
                "threshold": {"type": "string", "description": "hard items: the limit, with units"},
                "inputs": {"type": "array", "items": {"type": "string"},
                           "description": "hard items: the cited inputs (file and location) the check uses"},
                "path": {"type": "string", "description": "deliverable items: the path to hand in"}},
            "required": ["id", "type", "text", "source"]}}},
            "required": ["items"]}}},
    {"type": "function", "function": {
        "name": "checklist_change",
        "description": "Change the checklist after it exists: add, modify or delete an item. Needs a reason and a "
                       "source citation; creates a new checklist version and is logged.",
        "parameters": {"type": "object", "properties": {
            "action": {"type": "string", "enum": ["add", "modify", "delete"]},
            "reason": {"type": "string"}, "source": {"type": "string"},
            "item": {"type": "object", "description": "add/modify: the full item, as in checklist_submit"},
            "id": {"type": "string", "description": "delete: the item id"}},
            "required": ["action", "reason", "source"]}}},
    {"type": "function", "function": {
        "name": "check_set",
        "description": "Set the executable check for a hard (or soft) item: a Python 3 script written from the "
                       "requirement text and its cited inputs. Read every deliverable only through D('/abs/path'); "
                       "read inputs directly. Call report(passed, shortfall, case) once per scenario, case or load "
                       "combination the requirement names; shortfall is the normalized amount by which it fails "
                       "(0 when it passes), e.g. (demand - capacity) / capacity. For each decisive derived value the "
                       "check computes, call reproduce(name, value, units). Exit normally; any error or a missing "
                       "report leaves the item unchecked. Replacing an existing check needs a reason and a source.",
        "parameters": {"type": "object", "properties": {
            "id": {"type": "string"}, "script": {"type": "string"},
            "reason": {"type": "string"}, "source": {"type": "string"}},
            "required": ["id", "script"]}}},
    {"type": "function", "function": {
        "name": "checks_run",
        "description": "Run every check against the deliverables now on disk and list what is still open "
                       "(deliverables, hard items, decisive values).",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {
        "name": "value_cite",
        "description": "Record a decisive value. Copied from a record: kind 'copied' with file, location "
                       "and units; the harness confirms value and units there. Locations: spreadsheet 'Sheet!B7'; "
                       "PDF 'page 4'; Word 'page 4', 'paragraph 12', 'table 2' or 'section <heading>'; CSV "
                       "'row 3'. Computed: kind 'derived' with the hard item whose check computes it and states it "
                       "with reproduce(name, value, units).",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string"}, "kind": {"type": "string", "enum": ["copied", "derived"]},
            "value": {"type": ["number", "string"]}, "units": {"type": "string"},
            "file": {"type": "string"}, "location": {"type": "string"},
            "units_location": {"type": "string", "description": "optional: a cell holding the units"},
            "check": {"type": "string", "description": "derived: the hard item id"}},
            "required": ["name", "kind", "value", "units"]}}},
    {"type": "function", "function": {
        "name": "conclusion_record",
        "description": "Record a go/no-go conclusion with its supporting and blocking facts.",
        "parameters": {"type": "object", "properties": {
            "id": {"type": "string"}, "statement": {"type": "string"},
            "supporting": {"type": "array", "items": {"type": "string"}},
            "blocking": {"type": "array", "items": {"type": "string"}}},
            "required": ["id", "statement", "supporting", "blocking"]}}},
]
NAMES = {t["function"]["name"] for t in TOOLS}

PROMPT = """

How to work (the harness enforces this):
1. Read the task and its inputs, then call checklist_submit with every requirement (hard, soft, deliverable), each \
with its source.
2. For each hard item, call check_set with an executable check written from the requirement text and the cited \
inputs. Cover every scenario, case or load combination the requirement names.
3. Record each decisive value with value_cite (a derived value is stated by its check with reproduce) and each \
go/no-go conclusion with conclusion_record.
4. Use checks_run to see what is open. Make every hard item pass before any cost or quality optimization.
5. Reply without a tool call to finish. The harness refuses while any hard item or decisive value is failed, \
unchecked or unsupported, or any deliverable is missing, broken or a placeholder."""


async def sync_deliverables(session, state):
  """Deliverable items inside the task folder join the tracked paths (E2: nothing is
  written; placeholders appear only in the finalizer). Returns (new paths, paths outside
  the task folder, which are not tracked)."""
  base = getattr(state, "base", None) or session.workdir
  outside = []
  new = [p for p in gate.deliverable_paths_from_checklist(state.checklist, base, outside, session.workdir,
                                                          session.instruction)
         if p not in state.ckpts.paths]
  if new:
    state.ckpts.add_paths(new)
  return new, outside


def _outside_text(state, outside):
  if not outside:
    return ""
  base = getattr(state, "base", "")
  return (f" Not tracked (outside the task folder {base} and not named by the task, or temporary): {outside}. "
          "Deliverables go where the task says, inside the task folder.")


def note_change(state, entry):
  """A change as separate detail lines (header, item before, item after), so no line
  comes near the kit's per-message cap."""
  head = {k: v for k, v in entry.items() if k not in ("before", "after")}
  state.note("checklist_change", **head)
  for side in ("before", "after"):
    if entry.get(side) is not None:
      state.note(f"checklist_change_{side}", version=entry["version"], item=entry[side])


def _open_text(result):
  if not result["open"]:
    return "Nothing open: every deliverable, hard item and decisive value is resolved."
  return "Open:\n" + "\n".join(f"- {x}" for x in result["open"][:40])


async def handle(session, state, name, args):
  cl = state.checklist
  try:
    if name == "checklist_submit":
      v = cl.submit(args.get("items"))
      _new, outside = await sync_deliverables(session, state)
      state.note("checklist", version=v, items=list(cl.items.values()))
      counts = {t: len(cl.of_type(t)) for t in cl_mod.TYPES}
      return (f"checklist version {v}: {counts['hard']} hard, {counts['soft']} soft, {counts['deliverable']} "
              f"deliverable items." + _outside_text(state, outside) + " Next: a check for each hard item (check_set).")
    if name == "checklist_change":
      v = cl.change(args.get("action"), args.get("reason"), args.get("source"), args.get("item"), args.get("id"))
      note_change(state, cl.log[-1])
      _new, outside = await sync_deliverables(session, state)
      return f"checklist version {v}: {cl.log[-1]['action']} {cl.log[-1]['id']} logged." + _outside_text(state, outside)
    if name == "check_set":
      before = len(cl.log)
      v = cl.set_script(args.get("id"), args.get("script"), args.get("reason"), args.get("source"))
      if len(cl.log) != before:
        note_change(state, cl.log[-1])
      return f"check for {args.get('id')} set (checklist version {v}). Use checks_run to see its result."
    if name == "checks_run":
      result = await gate.assess(session, state)
      ev = result["eval"]
      lines = [f"checklist version {result['version']}"]
      for i, st in ev.get("checks", {}).items():
        lines.append(f"{i}: {st}" + (f" (shortfall {ev['shortfall']:.3g} total)" if st == "failed" else ""))
      return "\n".join(lines + [_open_text(result)])
    if name == "value_cite":
      rec = cl.cite_value(args)
      return f"value {rec['name']} recorded ({rec['kind']}); the harness confirms it when the checks run."
    if name == "conclusion_record":
      c = cl.record_conclusion(args.get("id"), args.get("statement"), args.get("supporting"), args.get("blocking"))
      return f"conclusion {c['id']} recorded with {len(c['supporting'])} supporting and {len(c['blocking'])} blocking facts."
  except cl_mod.ChecklistError as exc:
    return f"error: {exc}"
  return f"error: there is no tool named {name}"


def parse_args(fn):
  try:
    args = json.loads(fn.get("arguments") or "{}")
  except ValueError as exc:
    return None, f"error: the arguments are not JSON ({exc}); send the call again"
  if not isinstance(args, dict):
    return None, "error: the arguments must be a JSON object"
  return args, None
