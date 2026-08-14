Analyse the source and produce the following, each in its own table:

1. **Confirmed functional requirements** — behaviour the source states
   explicitly. One requirement per row, each with the actor who performs it and
   the verbatim source sentence that supports it.
2. **Non-functional statements** — quality attributes the source mentions.
   For each, decide whether it is testable as written, and if not, name the
   measurement that is missing.
3. **Ambiguities** — phrases with more than one defensible reading. Give each
   plausible interpretation, and state the decision needed to settle it.
4. **Gaps** — decisions or business rules the source does not make but that the
   feature cannot be built or tested without.
5. **Assumptions** — things a reader would naturally fill in from experience.
   Record each one together with the risk of it being wrong. Never carry an
   assumption forward as a confirmed requirement.
6. **Risks** — business and security exposure implied by the confirmed items and
   the gaps. Link each risk to the gap that causes it, where one exists.
7. **Clarification questions** — the five questions that would unblock the most
   downstream work, each addressed to a named stakeholder role.

Cover every sentence of the source. If a sentence produces no confirmed
requirement, it must appear somewhere in the ambiguity, gap, or non-functional
tables — a sentence that appears in no table at all is an omission.
