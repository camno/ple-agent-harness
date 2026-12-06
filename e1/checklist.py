"""Requirements checklist with versioning (E1 v1.4 section 2 items 2 and 4), and the
records of decisive values and go/no-go conclusions (item 5).

The model builds the checklist once at the start (version 1). Every later change (adding,
modifying or deleting an item, replacing a check script, downgrading hard to soft) needs a
stated reason and a source citation, creates a new version and is logged. Setting an
item's first check needs no reason but also creates a new version, so evaluations made
without that check are never ranked against evaluations made with it.
Item types: hard (needs a threshold and cited inputs, and an executable check), soft
(optional check, counted for ranking), deliverable (a required path; joins the harness's
deliverable list under the same filter as paths from the instruction).
"""

import copy
import re

ID_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,40}$")
TYPES = ("hard", "soft", "deliverable")
MAX_ITEMS = 80
MAX_TEXT = 1000
MAX_SCRIPT = 20_000


class ChecklistError(ValueError):
  pass


def _s(x, n, what, required=True):
  if x is None or (isinstance(x, str) and not x.strip()):
    if required:
      raise ChecklistError(f"{what} is required")
    return None
  if not isinstance(x, str):
    raise ChecklistError(f"{what} must be text")
  if len(x) > n:
    raise ChecklistError(f"{what} is longer than {n} characters")
  return x.strip()


def clean_item(raw):
  if not isinstance(raw, dict):
    raise ChecklistError("each item must be an object")
  iid = raw.get("id")
  if not isinstance(iid, str) or not ID_RE.match(iid):
    raise ChecklistError(f"item id {iid!r}: use 1-40 letters, digits, '_', '.', '-'")
  typ = raw.get("type")
  if typ not in TYPES:
    raise ChecklistError(f"item {iid}: type must be one of {TYPES}")
  item = {"id": iid, "type": typ, "text": _s(raw.get("text"), MAX_TEXT, f"item {iid}: text"),
          "source": _s(raw.get("source"), 300, f"item {iid}: source (file and page, sheet and cell, or clause)")}
  if typ == "hard":
    item["threshold"] = _s(raw.get("threshold"), 300, f"item {iid}: threshold")
    inputs = raw.get("inputs")
    if not isinstance(inputs, list) or not inputs or not all(isinstance(x, str) and x.strip() for x in inputs):
      raise ChecklistError(f"item {iid}: inputs must list the cited inputs (file and location)")
    item["inputs"] = [x.strip()[:300] for x in inputs[:20]]
  if typ == "deliverable":
    item["path"] = _s(raw.get("path"), 300, f"item {iid}: path")
  return item


class Checklist:
  def __init__(self):
    self.version = 0  # 0: not yet built
    self.items = {}  # id -> item (insertion order kept)
    self.scripts = {}  # id -> check script (hard or soft items)
    self.values = {}  # name -> decisive value record
    self.conclusions = {}  # id -> conclusion record
    self.log = []  # change log: changes that need a reason (reported as checklist_changes)
    self.added_checks = []  # first checks (new version, no reason needed)

  # ---------------------------------------------------------------- building
  def submit(self, items):
    if self.version:
      raise ChecklistError("the checklist exists; use checklist_change (with a reason and a source) to change it")
    if not isinstance(items, list) or not items:
      raise ChecklistError("items must be a non-empty list")
    if len(items) > MAX_ITEMS:
      raise ChecklistError(f"at most {MAX_ITEMS} items")
    clean = [clean_item(x) for x in items]
    ids = [x["id"] for x in clean]
    if len(set(ids)) != len(ids):
      raise ChecklistError("item ids must be unique")
    self.items = {x["id"]: x for x in clean}
    self.version = 1
    return self.version

  def change(self, action, reason, source, item=None, item_id=None):
    """add | modify | delete. Returns the new version."""
    if not self.version:
      raise ChecklistError("submit the checklist first (checklist_submit)")
    reason = _s(reason, 500, "reason")
    source = _s(source, 300, "source")
    if action == "add":
      new = clean_item(item)
      if new["id"] in self.items:
        raise ChecklistError(f"item {new['id']} exists; use modify")
      if len(self.items) >= MAX_ITEMS:
        raise ChecklistError(f"at most {MAX_ITEMS} items")
      before = None
      self.items[new["id"]] = new
    elif action == "modify":
      new = clean_item(item)
      if new["id"] not in self.items:
        raise ChecklistError(f"no item {new['id']}")
      before = copy.deepcopy(self.items[new["id"]])
      self.items[new["id"]] = new
      if before["type"] == "hard" and new["type"] != "hard":
        action = "downgrade"
    elif action == "delete":
      if item_id not in self.items:
        raise ChecklistError(f"no item {item_id}")
      before = self.items.pop(item_id)
      self.scripts.pop(item_id, None)
      new = None
    else:
      raise ChecklistError("action must be add, modify or delete")
    self.version += 1
    self.log.append({"version": self.version, "action": action, "id": (new or before)["id"],
                     "reason": reason, "source": source, "before": before, "after": new})
    return self.version

  def set_script(self, item_id, script, reason=None, source=None):
    """A first check needs no reason; replacing one needs a reason and a source. Both
    create a new checklist version."""
    if item_id not in self.items or self.items[item_id]["type"] not in ("hard", "soft"):
      raise ChecklistError(f"{item_id!r} is not a hard or soft item")
    script = _s(script, MAX_SCRIPT, "script")
    if item_id in self.scripts:
      reason = _s(reason, 500, "reason (replacing a check is a versioned change)")
      source = _s(source, 300, "source (replacing a check is a versioned change)")
      self.version += 1
      self.log.append({"version": self.version, "action": "replace_check", "id": item_id,
                       "reason": reason, "source": source})
    else:
      # a first check needs no reason, but it changes what "validated" means: a new version,
      # so evaluations made without this check are never compared with ones made with it
      self.version += 1
      self.added_checks.append({"version": self.version, "id": item_id})
    self.scripts[item_id] = script
    return self.version

  # ---------------------------------------------------------------- decisive values
  def cite_value(self, rec):
    """rec: name, value, units, kind ('copied' | 'derived'); copied: file, location;
    derived: check (a hard item whose check reproduces it)."""
    if not self.version:
      raise ChecklistError("submit the checklist first (checklist_submit)")
    name = rec.get("name")
    if not isinstance(name, str) or not ID_RE.match(name):
      raise ChecklistError("name: use 1-40 letters, digits, '_', '.', '-'")
    kind = rec.get("kind")
    if kind not in ("copied", "derived"):
      raise ChecklistError("kind must be copied (taken from a record) or derived (computed)")
    value = rec.get("value")
    if isinstance(value, bool) or not isinstance(value, (int, float, str)) or (isinstance(value, str) and not value.strip()):
      raise ChecklistError("value must be a number or text")
    out = {"name": name, "kind": kind, "value": value, "units": _s(rec.get("units"), 60, "units")}
    if kind == "copied":
      out["file"] = _s(rec.get("file"), 300, "file")
      out["location"] = _s(rec.get("location"), 120, "location (sheet and cell, page, paragraph, table, section or row)")
      ul = _s(rec.get("units_location"), 120, "units_location", required=False)
      if ul:
        out["units_location"] = ul
    else:
      chk = rec.get("check")
      if chk not in self.items or self.items[chk]["type"] != "hard":
        raise ChecklistError("check must name the hard item whose check reproduces this value")
      out["check"] = chk
    self.values[name] = out
    return out

  def record_conclusion(self, cid, statement, supporting, blocking):
    if not isinstance(cid, str) or not ID_RE.match(cid):
      raise ChecklistError("id: use 1-40 letters, digits, '_', '.', '-'")
    facts = []
    for what, xs in (("supporting", supporting), ("blocking", blocking)):
      if not isinstance(xs, list) or not all(isinstance(x, str) for x in xs):
        raise ChecklistError(f"{what} must be a list of facts")
      facts.append([x[:300] for x in xs[:20]])
    self.conclusions[cid] = {"id": cid, "statement": _s(statement, 500, "statement"),
                             "supporting": facts[0], "blocking": facts[1], "status": "unchecked"}
    return self.conclusions[cid]

  # ---------------------------------------------------------------- views
  def of_type(self, typ):
    return [x for x in self.items.values() if x["type"] == typ]

  def changes(self):
    return len(self.log)
