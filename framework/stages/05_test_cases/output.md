Save the deliverable twice:

- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Test_Cases.xlsx` — one sheet per table
- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Test_Cases.md` — the same tables in markdown

**Table 1 — Test Cases**
`Test Case ID | Title | Scenario ID | Requirement IDs | Type | Priority | Precondition | Test Data | Status | Blocked By`

- `Test Case ID` uses `TC-nn`.
- `Requirement IDs` are inherited from the parent scenario and must match it.
- `Test Data` lists every value the steps consume, with placeholders in the
  `<PLACEHOLDER: ...>` form, or `NONE`.
- `Status` is `READY` or `BLOCKED`.

**Table 2 — Test Steps**
`Test Case ID | Step No | Actor | Action | Test Data Used | Expected Result | Traces To`

One row per step. `Step No` restarts at 1 for each test case. `Traces To` holds
the requirement ID that defines the expected result, or `NOT DEFINED IN SOURCE`
with the relevant `GAP-nn`.

**Table 3 — Traceability Matrix**
`Requirement ID | Scenario IDs | Test Case IDs | Chain Status`

One row per confirmed requirement from the requirement analysis, in upstream
order. `Chain Status` is `COMPLETE` (requirement to scenario to case),
`BLOCKED` (chain stops at a named gap), or `BROKEN` (a link is missing with no
recorded reason — which is a defect you should report rather than leave).

**Table 4 — Placeholder Register**
`Placeholder | Used In Test Case IDs | What The Business Must Supply | Related Gap`

Every distinct `<PLACEHOLDER: ...>` appears here exactly once. This table is the
handover list for whoever prepares the test data.
