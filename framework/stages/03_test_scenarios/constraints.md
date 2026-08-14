- Scenarios state intent, not execution. No step-by-step actions, no field-level
  test data, no expected UI text, no selectors, no automation code — those belong
  to the test case stage.
- Every scenario traces to at least one upstream ID. A scenario that covers
  nothing in the requirement analysis is out of scope and must be deleted, not
  justified.
- Do not invent preconditions. A precondition may only restate a confirmed
  requirement or a stated system state.
- Do not create scenarios for behaviour that merely seems standard for this kind
  of feature — timeouts, rate limits, retries, notifications, audit logging —
  unless the confirmed requirements define them.
- One behaviour per scenario. If a title needs "and", it is two scenarios.
