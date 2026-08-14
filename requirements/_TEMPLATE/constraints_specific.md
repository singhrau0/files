<!--
TEMPLATE:UNFILLED — delete this whole comment once you have filled the file in.
THE DO-NOT-INVENT LIST FOR THIS REQUIREMENT.

Generic grounding rules already live in framework/shared/constraints_grounding.md
and apply automatically. This file names the specific values a model is most
likely to supply from experience for THIS domain — the traps particular to it.

Write one line per trap, in the form "Do not invent <thing>".

Payments:      currency rounding, gateway timeouts, retry counts, refund windows,
               settlement timing, fee structures, limits.
Signup:        mandatory fields, verification flow, uniqueness rules, age limits,
               consent capture, duplicate handling.
Admin portal:  role names, permission matrices, approval chains, audit retention,
               bulk-action limits, impersonation rules.
Search/report: default sort, page sizes, result caps, filter precedence,
               export formats, data freshness.

If you leave this file as-is, the pipeline still runs — the entry is optional in
every stage.json. Filling it in is what makes the audits sharp.

Delete this comment and replace everything below.
-->

- Do not invent <domain-specific values that are not in source.md>.
