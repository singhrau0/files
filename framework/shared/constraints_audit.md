- Audit the artifact exactly as supplied. Do not rewrite it, correct it, complete
  it, or produce an improved version alongside your findings.
- Every finding must name the specific table and row ID it applies to, and quote
  the offending text. Findings that cannot be anchored to a location are removed.
- Judge only against the authoritative source and the checklist. Do not fail an
  item because a different reasonable approach exists.
- Do not invent source content in order to test the artifact against it.
- Assign severity from the fixed scale below; do not invent new severity levels.
  - `CRITICAL` — content not traceable to source (invented rule, threshold, or
    permission), or a wrong statement that will propagate downstream.
  - `MAJOR` — a source statement is not covered at all, tables are merged or
    mis-scoped, or an unresolved item is not marked `OPEN`.
  - `MINOR` — ID format, ordering, wording, or column-discipline problems that do
    not change meaning.
- Do not adjust a severity to influence the verdict. Assign severity from the
  defect, then let the verdict rule in the output format decide the outcome.
