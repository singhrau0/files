Save the deliverable twice:

- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Requirement_Audit.xlsx` — one sheet per table
- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Requirement_Audit.md` — the same tables in markdown

**Table 1 — Check Results**
`Check No | Check Name | Result | Evidence`

`Result` is `PASS`, `FAIL`, or `N/A`. `Evidence` names what you examined and what
you found — for a pass, say what you verified, not merely "ok".

**Table 2 — Findings**
`Finding ID | Check No | Severity | Artifact Location | Quoted Artifact Text | Defect | Required Correction`

`Artifact Location` is the table and row ID, e.g. `Table 1 / REQ-04`.
`Required Correction` states what the analyst must change, not the corrected text
itself.

**Table 3 — Source Coverage**
`Source Sentence | Covered By | Coverage Status`

One row per sentence of the authoritative source, quoted verbatim, in source
order. `Covered By` lists the artifact row IDs, or `NONE`. `Coverage Status` is
`COVERED` or `UNCOVERED`.

**Table 4 — Verdict**
`Prompt ID | Critical | Major | Minor | Verdict | Blocked Row IDs | Rationale`

Apply this rule exactly, with no discretion:
- `FAIL` — one or more `CRITICAL` findings.
- `PASS_WITH_FINDINGS` — no `CRITICAL`, one or more `MAJOR`.
- `PASS` — no `CRITICAL` and no `MAJOR`.
- `BLOCKED` — the artifact was not supplied or could not be read.

Finally, write the machine-readable gate file that the pipeline reads, at
`{{ARTIFACT_DIR}}/verdict.json`:

```json
{
  "stage": "requirement_audit",
  "prompt_id": "{{PROMPT_ID}}",
  "verdict": "PASS | PASS_WITH_FINDINGS | FAIL | BLOCKED",
  "counts": { "critical": 0, "major": 0, "minor": 0 },
  "blocked_ids": [],
  "date": "{{BUILD_DATE}}"
}
```

`blocked_ids` lists the artifact rows a downstream stage must not build on.
