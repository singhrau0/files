Derive test scenarios from the confirmed requirements in the upstream analysis.

1. **Cover every confirmed requirement.** Each `REQ-nn` and each testable `NFR-nn`
   gets at least one scenario. A requirement with no scenario is a coverage
   defect, so if one genuinely cannot be tested, record it as a blocked scenario
   with the reason rather than dropping it.
2. **Derive scenario types from what the source supports.** For each requirement,
   consider positive, negative, boundary, alternate-flow, and permission
   variants — and include a variant only when the source or the confirmed
   requirements define the behaviour it would assert. A negative scenario whose
   expected outcome is not stated anywhere is an invented scenario.
3. **Turn gaps into blocked scenarios.** Where an `OPEN` gap prevents a scenario
   from having a definite expected outcome, write the scenario, mark it
   `BLOCKED`, and name the `GAP-nn` that blocks it. This is how open decisions
   stay visible instead of being quietly resolved.
4. **Do not build on blocked rows.** Any requirement listed in the audit's
   blocked IDs must not produce a `READY` scenario. Reference it as `BLOCKED`
   against the audit finding instead.
5. **Produce a coverage matrix** mapping every upstream requirement ID to the
   scenarios that cover it, so the scenario audit can verify coverage mechanically.
