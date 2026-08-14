1. **Traceability.** Every row in Table 1 carries a verbatim source quote, and
   that quote genuinely supports the stated requirement. Flag paraphrases,
   quotes that do not contain the behaviour claimed, and empty evidence cells.
2. **No invention.** No threshold, limit, duration, count, format rule,
   permission, account state, or role appears anywhere in the artifact unless the
   source states it. Check Table 1 and Table 2 especially closely.
3. **Source coverage.** Every sentence of the source is accounted for by at least
   one row in some table. Name any sentence that appears nowhere.
4. **Vagueness handling.** Every vague qualifier in the source ("secure", "fast",
   "user-friendly", "additional access", and any comparable term) appears in
   Table 2 or Table 5 with the missing measurement or the competing
   interpretations named. Flag any that were quietly treated as satisfied.
5. **Table separation.** Confirmed requirements, assumptions, gaps, and
   ambiguities are in their own tables and have not bled into one another. In
   particular, no row in Table 1 is an inference, and no row in Table 4 is
   written as though it were settled.
6. **Status discipline.** Every unresolved item is marked `OPEN`. No item is
   marked `CONFIRMED` while the decision it depends on is still open.
7. **ID integrity.** IDs follow `<PREFIX>-<NN>`, are unique within their table,
   have no gaps in the sequence, and every cross-reference (`Related Gap`)
   points at an ID that exists.
8. **Stage boundary.** The artifact contains no test scenarios, no test cases, no
   step-level detail, and no automation code.
9. **Atomicity.** No row bundles two requirements, two gaps, or two questions
   together, whether by "and", "or", or a list inside one cell.
10. **Completeness of cells.** No cell is blank; unknowns are written as `NONE`
    or `NOT STATED IN SOURCE` rather than left empty.
