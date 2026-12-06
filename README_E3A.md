# E3a harness: E0 plus delivery insurance (Nov 22, 2026)

Branch `e3a`, starting from `e2` (15c92ca). Status: development build, not pre-registered,
not frozen. First use: development runs on heat-rejection, lv-cable and wind.

## Why
E1, E2 and E3 all scored about 0.35 on heat-rejection-life-cycle-cost, against E0's 0.68 and
1.00. E3's harness-judged conditions worked as designed (no false pass), yet its design was
feasible and clearly worse than E0's (net savings $131k / $132k / $134k against E0's $172k /
$234k / $223k). The checklist workflow (about 25 extra tool calls and a prompt about
requirements, conditions and checks) appears to pull the model toward satisfying its own
constraints rather than optimizing the design. E3a returns to E0's engineering behaviour and
keeps only the parts that protect delivery.

## What E3a is
| Part | E3a |
| --- | --- |
| System prompt | E0's, word for word |
| Tools offered | E0's (bash, read_file, write_file, MCP); none of the six checklist tools |
| Finish | E0's: the model's final reply ends the run; no completion gate, no refusals |
| Deliverable paths | E2's: resolved against the task folder; inputs skipped; temporary paths never deliverables |
| Placeholders | written only by the finalizer, for a deliverable still missing at the end (C4 then reports absence) |
| Checkpoints and restore | kept: copy-on-change after every tool call; a later broken write is rolled back to the last complete package |
| Finalizer | kept: on every exit path (done, crash, cost, deadline), selects and restores the package by code, sends PLE_RECORD last |
| Cost | E2's: ledger, refused calls $0, $10 runaway guard on billed spend |
| Cutoff | E1's: nothing dispatched after T1 = D − 10 min |

The checklist, check, condition and source modules remain in the tree but are not used
(serve.py never offers their tools or calls the gate).

## Files
Changed: `serve.py` (prompt, tools, finish, tool dispatch). New: `tests/test_e3a.py` (9 checks).
Removed: `tests/test_e1_batch2.py` (it tests the checklist workflow and the gate, which E3a
does not use).

## Tests
batch 1: 53 (55 with the test-file libraries); review: 90; e2: 23; e3a: 9.
