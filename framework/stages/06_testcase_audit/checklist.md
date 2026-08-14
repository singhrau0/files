1. **Scenario coverage.** Every `READY` scenario has at least one test case, and
   every `BLOCKED` scenario is carried forward as a blocked row rather than dropped.
2. **Parentage.** Every test case names exactly one scenario that exists, and the
   requirement IDs it lists match that scenario's. Flag any case that has
   acquired or lost a requirement link on the way down.
3. **Expected result traceability.** Every step's expected result traces to a
   confirmed requirement, or is explicitly marked as not defined in source with a
   named gap. Silently plausible expected results are the primary defect to hunt.
4. **No invented data.** Every concrete value in `Test Data` or in a step is
   either stated in the source or written in the `<PLACEHOLDER: ...>` form. A
   realistic literal that the source never supplied is a critical finding.
5. **No invented interface detail.** No expected UI text, error wording, field
   label, screen name, or status code appears unless the source states it.
6. **Executability.** Each step is a single observable action with a single
   observable result, ordered from the stated precondition, and needs no
   judgement call from the tester. Flag any step that says "verify it works" or
   similar.
7. **Precondition completeness.** Each test case's preconditions are sufficient
   to reach step 1, and every state they name is either stated in the source or a
   marked placeholder.
8. **Traceability matrix accuracy.** The artifact's matrix matches the chain you
   verified independently. An overstated `COMPLETE` is a critical finding.
9. **Placeholder register completeness.** Every distinct placeholder used anywhere
   in the artifact appears in the register exactly once, and every register entry
   is actually used.
10. **Altitude and hygiene.** No automation code, selectors, or payloads. IDs
    follow `TC-nn` without gaps or reuse, step numbers restart at 1 per case, one
    action per step, and no cell is blank.
