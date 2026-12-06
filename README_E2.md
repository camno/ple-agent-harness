# E2 harness: E1 with the defects found in the E1 pilot fixed (Nov 21, 2026)

Branch `e2`, starting from `e1` (tag `e1`, 9ef7b78). Status: development build. It is not
pre-registered and not frozen. The first use is development runs on the three tasks where E1
hit the cost stop; these are not a registered comparison.

## Why
The E1 pilot (pre-registered analysis, E1 − E0 = −0.125, did not advance) lost mainly on
heat-rejection-life-cycle-cost. The post-hoc diagnosis is in the lab notebook (Nov 21):
- **Cost stop.** 6 of the 12 E1 runs (both pairs of heat-rejection, lv-cable and wind) stopped
  at $3.50 of spend plus estimate, while their real billed spend was only $1.69–2.57. Each
  estimate assumed the full output cap and uncached input (about $0.40–0.52 per call against
  about $0.02–0.03 billed). Calls the API refused (a 429 quota error) were also counted at
  their estimate.
- **Deliverable paths.** Relative paths were resolved against the working directory instead
  of the task folder. The task folder and `task.md` were tracked as deliverables, and
  placeholders were written at wrong paths. On heat-rejection pair 2, the model spent rounds
  investigating the `PLE_PLACEHOLDER` files and testing the harness, and the run ended with an
  invalid package (score 0).

## Changes
| Area | E1 | E2 |
| --- | --- | --- |
| Base folder | working directory | the task folder named by "You are working in `…`" (else the working directory) |
| Inputs | tracked if named in an "ask" sentence | a path that exists at the start is an input, unless it lies in an output folder; the task folder itself never counts; bare names resolve against the task folder |
| Path reading | against the working directory | a relative path is read from the working directory when that lands inside the task folder (the model's `task/output/x.zip`), else from the task folder (the task's `output/x.zip`), so the folder name is never doubled; temporary paths (`/tmp`, `/var/tmp`, `/dev`, `/proc`, `/run`) outside the task folder are never deliverables |
| Checklist deliverables | any path | tracked if inside the task folder, or outside it only when the instruction names that exact path (a task may ask for a file elsewhere); anything else is reported back to the model ("Not tracked …") |
| Setup | hashed every named path, including whole folders | one light existence test per path; the task folder is excluded before anything is checked |
| Placeholders | written at setup and when the checklist adds a deliverable | never written while the model works; the finalizer still fills whatever is missing at the end (C4 then reports absence) |
| Cost rule | stop when spend + next estimate > $3.50 | runaway guard: no new call once **billed** spend reaches $10.00; estimates and imputed charges never count toward it (both stay in the ledger) |
| Refused calls | imputed at the full estimate | a call the API refused with an HTTP error status (429, 400, 5xx) costs $0 and is logged as failed |
| Other unreported calls | imputed at the full estimate | imputed at twice the mean billed call, capped at the estimate |
| System prompt | "The harness has created placeholder files …" | "The harness tracks the deliverable paths and never writes to them while you work; you do not need to test it." |

Unchanged: checklist, executable checks, source support, gate, checkpoints and selection,
cutoffs, finalizer, record.

## Files
`e1/cost.py`, `e1/deliver.py`, `e1/gate.py`, `e1/tools.py`, `serve.py`; tests:
`tests/test_e1_batch1.py` (cost checks updated to the E2 rule), `tests/test_e1_review.py`
(setup check updated: nothing is written), new `tests/test_e2.py` (17 checks).

## Tests
batch 1: 53; batch 2: 49 (about 50 with the test-file libraries); review: 90; e2: 23.

## Codex single pass (Nov 21) and what is deferred
One diff-only pass before the development runs. Fixed: path doubling for checklist paths
written from the working directory; setup hashing the task folder; temporary or unnamed paths
outside the task folder; a guard that counted imputed charges. Deferred to the full review
before any E2 freeze: a task that asks for an existing starter file to be saved back in place
(for example a bare `report.xlsx` that already exists) is treated as an input, so it is not
tracked unless the model's checklist names it. None of the three development tasks works that
way.

## Analysis-tool note
The frozen analyzer still caps a winner's per-task mean cost at $4.00 (and at most 2× the
comparator). The development runs will show what E2 really costs on the long tasks. If that
is above $4, the cap needs a dated SAP and analyzer amendment before any formal E2 pilot.
