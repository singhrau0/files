Produce the seven tables below, one item per row.

Save the deliverable twice, so that the audit stage can read it without the
workbook being attached:

- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Requirement_Analysis.xlsx` — one sheet per table
- `{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Requirement_Analysis.md` — the same tables in
  markdown, in the same order

**Table 1 — Confirmed Requirements**
`Requirement ID | Type | Requirement | Actor | Source Evidence | Status`

**Table 2 — Non-Functional Statements**
`NFR ID | Original Statement | Category | Testable Now? | Missing Measurement | Status`

**Table 3 — Gaps**
`Gap ID | Category | Missing Decision | Business/Testing Impact | Priority | Status`

**Table 4 — Assumptions**
`Assumption ID | Assumption | Why It May Seem Reasonable | Risk If Incorrect | Status`

**Table 5 — Ambiguities**
`Ambiguity ID | Original Phrase | Possible Interpretations | Required Decision`

**Table 6 — Risks**
`Risk ID | Risk | Cause | Potential Impact | Related Gap`

**Table 7 — Initial Clarification Questions**
`Question ID | Category | Question | Suggested Stakeholder | Priority | Status`

Column rules:
- `Source Evidence` is a verbatim quote from section 3, in quotation marks. Never
  a paraphrase, never a line number on its own.
- `Original Statement` and `Original Phrase` are likewise verbatim.
- `Related Gap` holds a `GAP-nn` ID or the literal `NONE`.
- `Priority` is one of `HIGH`, `MEDIUM`, `LOW`, judged by how much downstream work
  the item blocks.
- Leave no cell empty. Use `NONE` or `NOT STATED IN SOURCE` explicitly.
