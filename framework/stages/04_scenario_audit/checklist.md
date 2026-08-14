1. **Requirement coverage.** Every confirmed requirement and every testable
   non-functional statement in the upstream analysis has at least one scenario,
   or is explicitly recorded as blocked with a named cause.
2. **Coverage matrix accuracy.** The artifact's coverage matrix matches the
   coverage you verified independently. Flag any requirement the matrix claims is
   covered by a scenario that does not actually assert that requirement.
3. **No orphan scenarios.** Every scenario names at least one upstream ID, and
   every ID it names exists in the requirement analysis.
4. **No invented behaviour.** No scenario asserts an outcome that the confirmed
   requirements do not define. Pay particular attention to negative and boundary
   scenarios, which are where invented thresholds and error messages appear.
5. **Blocked rows respected.** No scenario is marked `READY` while it depends on
   a requirement row the requirement audit listed as blocked, or on an `OPEN` gap.
6. **Gaps preserved.** Open decisions from the requirement analysis surface as
   `BLOCKED` scenarios or as deliberate exclusions. Flag any gap that has been
   quietly resolved by a scenario asserting a specific outcome.
7. **Type discipline.** Each scenario's declared type matches what it actually
   does, and the type list has not been padded with variants the source cannot
   support.
8. **No duplication.** No two scenarios assert the same behaviour for the same
   actor under the same precondition. Near-duplicates that differ only in wording
   are findings.
9. **Altitude.** No scenario contains step-by-step actions, concrete test data,
   expected UI strings, or automation detail. That content belongs to the test
   case stage and its presence here means the stages have blurred.
10. **Atomicity and completeness.** One behaviour per scenario, no bundling with
    "and", no empty cells, and IDs that follow `SC-nn` without gaps or reuse.
