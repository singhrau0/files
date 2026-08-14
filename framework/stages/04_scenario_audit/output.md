Save the deliverable twice:

- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Scenario_Audit.xlsx` — one sheet per table
- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Scenario_Audit.md` — the same tables in markdown

**Table 1 — Check Results**
`Check No | Check Name | Result | Evidence`

**Table 2 — Findings**
`Finding ID | Check No | Severity | Scenario ID | Quoted Artifact Text | Defect | Required Correction`

**Table 3 — Independent Coverage Verification**
`Requirement ID | Artifact Claims Covered By | Auditor Verified Covered By | Match? | Comment`

One row per confirmed requirement in the upstream analysis. `Match?` is `YES` or
`NO`; every `NO` must have a corresponding finding in Table 2.

**Table 4 — Verdict**
`Prompt ID | Critical | Major | Minor | Verdict | Blocked Scenario IDs | Rationale`

Apply this rule exactly, with no discretion:
- `FAIL` — one or more `CRITICAL` findings.
- `PASS_WITH_FINDINGS` — no `CRITICAL`, one or more `MAJOR`.
- `PASS` — no `CRITICAL` and no `MAJOR`.
- `BLOCKED` — the artifact was not supplied or could not be read.

Then write the gate file at `{{ARTIFACT_DIR}}/verdict.json`:

```json
{
  "stage": "scenario_audit",
  "prompt_id": "{{PROMPT_ID}}",
  "verdict": "PASS | PASS_WITH_FINDINGS | FAIL | BLOCKED",
  "counts": { "critical": 0, "major": 0, "minor": 0 },
  "blocked_ids": [],
  "date": "{{BUILD_DATE}}"
}
```
