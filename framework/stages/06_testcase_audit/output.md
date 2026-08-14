Save the deliverable twice:

- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_TestCase_Audit.xlsx` — one sheet per table
- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_TestCase_Audit.md` — the same tables in markdown

**Table 1 — Check Results**
`Check No | Check Name | Result | Evidence`

**Table 2 — Findings**
`Finding ID | Check No | Severity | Test Case ID | Step No | Quoted Artifact Text | Defect | Required Correction`

`Step No` holds the step number or `N/A` for case-level findings.

**Table 3 — End-to-End Traceability Verification**
`Requirement ID | Scenario IDs | Test Case IDs | Artifact Chain Status | Auditor Verified Status | Match? | Comment`

One row per confirmed requirement. Every `NO` in `Match?` needs a finding.

**Table 4 — Data Safety Review**
`Location | Value Found | Stated In Source? | Marked As Placeholder? | Severity | Comment`

One row per concrete value that is neither sourced nor marked. An empty table
here is a strong result — say so explicitly rather than leaving it blank.

**Table 5 — Release Verdict**
`Prompt ID | Critical | Major | Minor | Verdict | Blocked Test Case IDs | Rationale`

Apply this rule exactly, with no discretion:
- `FAIL` — one or more `CRITICAL` findings.
- `PASS_WITH_FINDINGS` — no `CRITICAL`, one or more `MAJOR`.
- `PASS` — no `CRITICAL` and no `MAJOR`.
- `BLOCKED` — the artifact was not supplied or could not be read.

Then write the gate file at `{{ARTIFACT_DIR}}/verdict.json`:

```json
{
  "stage": "testcase_audit",
  "prompt_id": "{{PROMPT_ID}}",
  "verdict": "PASS | PASS_WITH_FINDINGS | FAIL | BLOCKED",
  "counts": { "critical": 0, "major": 0, "minor": 0 },
  "blocked_ids": [],
  "date": "{{BUILD_DATE}}"
}
```

Close with a one-paragraph release statement in plain language: what a tester can
safely run today, what is waiting on a business decision, and which gap IDs must
close before the blocked cases become executable.
