"""Harness logs and the end-of-run record (E1_CLARIFICATIONS C7).

The kit writes each log message as one `harness: <text>` line of agent/<harness>.txt and
caps a message at 20,000 characters. So:
  - every log text is made single-line (line breaks and other line separators escaped)
    and can never begin with a record tag;
  - PLE_DETAIL lines carry details (one JSON object each, reported only);
  - the PLE_RECORD line is sent last, from the finalizer, in the exact C7 schema and at
    most 4,000 characters.
"""

import json

RECORD_TAG = "PLE_RECORD "
DETAIL_TAG = "PLE_DETAIL "
MAX_LOG = 19_000
MAX_RECORD = 4_000
_BREAKS = {"\r": "\\r", "\n": "\\n", " ": "\\u2028", " ": "\\u2029", "\x85": "\\x85",
           "\x0b": "\\x0b", "\x0c": "\\x0c", "\x1c": "\\x1c", "\x1d": "\\x1d", "\x1e": "\\x1e"}


def clean(text):
  """JSON-encoded log text (C7): one line, quotes and control characters escaped, other
  line separators escaped too, and never starting with a record tag."""
  text = json.dumps(str(text), ensure_ascii=False)[1:-1]
  for a, b in _BREAKS.items():
    text = text.replace(a, b)
  if text.startswith(("PLE_RECORD", "PLE_DETAIL")):
    text = "~" + text
  return text[:MAX_LOG]


async def log(session, text):
  await session.log(clean(text))


async def detail(session, obj):
  line = json.dumps(obj, ensure_ascii=True, allow_nan=False, default=str)
  if len(line) > MAX_LOG - len(DETAIL_TAG):
    line = json.dumps({"kind": obj.get("kind"), "truncated": True, "chars": len(line)})
  await session.log(DETAIL_TAG + line)


def build_record(ledger, refusals, stop_reason, deliverables_present, checklist_changes, rounds):
  rec = {"v": 1,
         "ledger": {"metered": float(ledger["metered"]), "imputed": float(ledger["imputed"]),
                    "calls": int(ledger["calls"])},
         "harness": {"refusals": int(refusals), "stop_reason": str(stop_reason)[:100],
                     "deliverables_present": bool(deliverables_present),
                     "checklist_changes": int(checklist_changes), "rounds": int(rounds)}}
  text = json.dumps(rec, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
  if len(text) > MAX_RECORD:  # cannot happen with this schema; guard anyway
    raise ValueError("record over 4,000 characters")
  return text


async def send_record(session, **fields):
  """Must be the last log message of the run."""
  await session.log(RECORD_TAG + build_record(**fields))
