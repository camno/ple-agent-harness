"""Runaway guard and the cost ledger (E2; E1 v1.4 section 6 changed after the E1 pilot;
C5; C7).

E1's $3.50 stop on spend + estimate stopped half its runs at $1.70-2.60 of real spend,
because the estimate assumed the full output cap and uncached input, and calls the API
refused were counted at that estimate. E2 keeps only a runaway guard:
  stop: no new call once billed spend reaches $10.00 (billed usage of completed calls at
      list prices, cached input at its rate); neither estimates nor imputed charges count.
  failed calls: a call the API refused with an HTTP error status (a 429 quota error, a
      400 or a 5xx) processed nothing and costs $0; it is counted and audited as failed.
  imputed: a call that ended otherwise without usage data (client timeout, cancellation,
      a dropped connection, a reply without usage) counts at a realistic figure: twice
      the mean billed cost of the completed calls so far, capped at its estimate (the
      estimate alone when no call has completed).
  estimate (before each dispatch, audit only) = prompt tokens + output cap, where prompt
      tokens = max(UTF-8 bytes of the full request / 2, previous reported prompt + output
      tokens + bytes appended since / 2); uncached input at $0.75/M, output at $3.75/M.
The SDK's automatic retries are disabled; every retry is a new dispatch through `admit`.
"""

import json

PRICE_IN, PRICE_CACHED, PRICE_OUT = 0.75e-6, 0.075e-6, 3.75e-6
BUDGET = 10.00  # runaway guard on spend so far


def request_bytes(request):
  return len(json.dumps(request, ensure_ascii=False, default=str).encode("utf-8"))


class CostMeter:
  def __init__(self, budget=None):
    self.budget = BUDGET if budget is None else budget
    self.metered = 0.0  # billed usage of completed calls
    self.imputed = 0.0  # realistic charges for calls that may have been billed without usage data
    self.calls = 0  # dispatched model calls
    self.failed = 0  # calls the API refused (HTTP error status): $0
    self.audit = []  # per call: estimate, billed, missed
    self._last_tokens = None  # prompt + output tokens of the previous response
    self._last_bytes = None  # request bytes of the previous call

  @property
  def spent(self):
    return self.metered + self.imputed

  def estimate(self, request, output_cap):
    """Dollar estimate and prompt-token estimate for `request` (output cap explicit)."""
    b = request_bytes(request)
    prompt = b / 2
    if self._last_tokens is not None and self._last_bytes is not None:
      prompt = max(prompt, self._last_tokens + max(0, b - self._last_bytes) / 2)
    return prompt * PRICE_IN + output_cap * PRICE_OUT, prompt, b

  def admit(self, request, output_cap):
    """Returns a ticket for the call, or None when the budget forbids it."""
    if output_cap is None or output_cap <= 0:
      raise ValueError("every call sets its output cap")
    est, prompt, b = self.estimate(request, output_cap)
    if self.metered >= self.budget:  # runaway guard on billed spend only
      return None
    self.calls += 1
    return {"n": self.calls, "estimate": est, "prompt_estimate": prompt, "bytes": b}

  def _realistic(self, ticket):
    done = [a["billed"] for a in self.audit if a.get("billed")]
    if not done:
      return ticket["estimate"]
    return min(ticket["estimate"], 2 * sum(done) / len(done))

  def settle(self, ticket, usage, failed=False):
    """Records a finished call once. `usage`: (prompt, cached, output) tokens, or None
    when the call ended without usage data. failed=True: the API refused the call with
    an HTTP error status, so nothing was processed ($0)."""
    if self.settled(ticket):
      return
    if usage is None and failed:
      self.failed += 1
      self.audit.append({"n": ticket["n"], "estimate": ticket["estimate"], "billed": 0.0, "failed": True})
      return
    if usage is None:
      charge = self._realistic(ticket)
      self.imputed += charge
      self.audit.append({"n": ticket["n"], "estimate": ticket["estimate"], "billed": None, "imputed": charge})
      self._last_tokens, self._last_bytes = None, None
      return
    prompt, cached, output = (max(0, int(x or 0)) for x in usage)
    cached = min(cached, prompt)
    billed = (prompt - cached) * PRICE_IN + cached * PRICE_CACHED + output * PRICE_OUT
    self.metered += billed
    self.audit.append({"n": ticket["n"], "estimate": ticket["estimate"], "billed": billed,
                       "missed": billed > ticket["estimate"]})
    self._last_tokens, self._last_bytes = prompt + output, ticket["bytes"]

  def settled(self, ticket):
    return any(a["n"] == ticket["n"] for a in self.audit)

  def ledger(self):
    return {"metered": round(self.metered, 6), "imputed": round(self.imputed, 6), "calls": self.calls}
