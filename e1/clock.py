"""One wall-clock cutoff for all work (E1 pre-registration v1.4, section 2 item 6).

D is the task deadline (taskbridge's `session.deadline`, monotonic seconds).
  T1 = D - 10 min: no new model call, MCP call, exec or check is dispatched after T1,
       and every call dispatched before T1 has a timeout ending no later than T1.
  T2 = D - 3 min: validation of candidate checkpoints stops; the best validated
       checkpoint is submitted.
With no deadline (local tests), both cutoffs are disabled.

Short time limits (the kit's own checks: 600 s smoke, 420 s MCP) scale the reserves down:
before T1 the smaller of 10 min and a quarter of the limit, before T2 the smaller of 3 min
and a tenth; the cap on one exec or MCP call likewise becomes the smaller of 600 s and a
quarter of the limit. Any limit of 40 minutes or more keeps exactly the pre-registered
values; every PLE task has 6 hours (E1_CLARIFICATIONS C8).
"""

import time

T1_BEFORE_SEC = 600
T2_BEFORE_SEC = 180
EXEC_CAP_SEC = 600  # taskbridge's own exec limit
CHECK_CAP_SEC = 60  # each check script


class Clock:
  def __init__(self, deadline=None, now=time.monotonic, limit=None):
    self.deadline = deadline
    self.now = now
    self.t1_before, self.t2_before = T1_BEFORE_SEC, T2_BEFORE_SEC
    self.exec_cap = EXEC_CAP_SEC
    if limit is not None and limit > 0:
      self.t1_before = min(T1_BEFORE_SEC, limit / 4)
      self.t2_before = min(T2_BEFORE_SEC, limit / 10)
      self.exec_cap = max(1, int(min(EXEC_CAP_SEC, limit / 4)))

  @classmethod
  def for_session(cls, session, now=time.monotonic):
    """The time limit is what is left when the harness starts."""
    deadline = getattr(session, "deadline", None)
    return cls(deadline, now, None if deadline is None else deadline - now())

  def until_t1(self):
    """Seconds left before T1 (None with no deadline)."""
    return None if self.deadline is None else self.deadline - self.t1_before - self.now()

  def until_t2(self):
    return None if self.deadline is None else self.deadline - self.t2_before - self.now()

  def until_deadline(self):
    return None if self.deadline is None else self.deadline - self.now()

  def submit_timeout(self, cap, margin=20):
    """Time for a submission step (restore, final hash, record) after validation: at most
    `cap`, ending `margin` seconds before the deadline itself. None when no time is left."""
    left = self.until_deadline()
    if left is None:
      return cap
    left -= margin
    if left <= 1:
      return None
    return max(1, min(cap, int(left)))

  def can_dispatch(self):
    left = self.until_t1()
    return left is None or left > 1

  def can_validate(self):
    left = self.until_t2()
    return left is None or left > 1

  def timeout(self, cap):
    """Timeout for a call dispatched now: at most `cap`, ending no later than T1.
    Returns None when nothing may be dispatched."""
    left = self.until_t1()
    if left is None:
      return cap
    if left <= 1:
      return None
    return max(1, min(cap, int(left)))

  def validation_timeout(self, cap):
    """Timeout for a validation step between T1 and T2 (ends no later than T2)."""
    left = self.until_t2()
    if left is None:
      return cap
    if left <= 1:
      return None
    return max(1, min(cap, int(left)))
