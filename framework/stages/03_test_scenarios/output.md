Save the deliverable twice:

- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Test_Scenarios.xlsx` — one sheet per table
- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Test_Scenarios.md` — the same tables in markdown

**Table 1 — Test Scenarios**
`Scenario ID | Scenario Title | Covers Requirement IDs | Type | Actor | Precondition | Expected Outcome | Priority | Status | Blocked By`

- `Scenario ID` uses `SC-nn`.
- `Covers Requirement IDs` is a comma-separated list of upstream IDs, never empty.
- `Type` is one of `POSITIVE`, `NEGATIVE`, `BOUNDARY`, `ALTERNATE`, `PERMISSION`.
- `Expected Outcome` states the observable result in one sentence, and must be
  traceable to a confirmed requirement. If the outcome is not defined anywhere,
  the scenario is `BLOCKED`.
- `Status` is `READY` or `BLOCKED`.
- `Blocked By` holds a `GAP-nn` or `FND-nn` ID, or `NONE`.

**Table 2 — Coverage Matrix**
`Requirement ID | Requirement Summary | Covered By Scenario IDs | Scenario Count | Coverage Status`

One row per confirmed `REQ-nn` and testable `NFR-nn` in the upstream analysis, in
upstream order. `Coverage Status` is `COVERED`, `BLOCKED`, or `UNCOVERED`. Every
upstream requirement appears here exactly once, including the ones you could not
cover — this table is the evidence the scenario audit checks against.

**Table 3 — Deliberate Exclusions**
`Exclusion ID | Behaviour Considered | Why No Scenario Was Written | Related Gap`

Record here anything a reader might expect to see tested but that the source does
not define — limits, thresholds, timeouts, retention rules, and the like.
This table is how you demonstrate the omission was a decision rather than an
oversight.
