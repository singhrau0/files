ID and status conventions, identical across every stage and every requirement:

- IDs use the pattern `<PREFIX>-<NN>` with a zero-padded two-digit sequence
  starting at 01, numbered per table (`REQ-01`, `NFR-01`, `GAP-01`, `ASM-01`,
  `AMB-01`, `RSK-01`, `Q-01`, `SC-01`, `TC-01`, `FND-01`).
- IDs are never reused, renumbered, or reordered once issued. If an item is
  withdrawn, keep its ID and set status `WITHDRAWN`.
- Traceability is by ID, always in the "child references parent" direction: a
  scenario names the requirement IDs it covers, a test case names its scenario
  ID, a finding names the row it is against. Parents never list their children.
- Status values are exactly one of: `CONFIRMED`, `OPEN`, `BLOCKED`, `WITHDRAWN`.
  `OPEN` means a decision is still owed by a stakeholder. `BLOCKED` means this
  item cannot proceed until a named `GAP-nn` is closed.
- One item per row. Never put two requirements, two scenarios, or two findings in
  a single row, and never use "and/or" to bundle them.
