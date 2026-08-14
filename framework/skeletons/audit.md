<!--
AUDIT SKELETON — do not edit per requirement, and do not edit per stage.

Defines the SHAPE of a reviewing prompt. An audit stage never regenerates the
artifact it reviews; it accepts or rejects it against the source and a checklist,
and records a verdict that gates the next stage.

Slots this skeleton requires:
  ROLE                 the auditor persona and independence rules
  CONTEXT              what system/feature is in scope
  SOURCE               the verbatim requirement text — the same ground truth the
                       artifact was supposed to be built from
  ARTIFACT_UNDER_AUDIT the deliverable being reviewed (inlined or attached)
  TASK                 what the audit must decide
  CHECKLIST            the numbered checks, each independently pass/fail
  CONSTRAINTS          auditor discipline
  OUTPUT_FORMAT        findings tables, verdict, and save path
-->

# {{PROMPT_ID}} — {{STAGE_TITLE}}

**Subject:** {{SUBJECT_TITLE}}
**Prompt assembled:** {{BUILD_DATE}}

---

## 1. Role

{{ROLE}}

## 2. Context

{{CONTEXT}}

## 3. Authoritative Source

This is the ground truth the artifact under audit was required to be built from.
Judge the artifact against this text only — not against what a well-designed
system would normally do.

{{SOURCE}}

## 4. Artifact Under Audit

{{ARTIFACT_UNDER_AUDIT}}

## 5. Task

{{TASK}}

## 6. Audit Checklist

Work through every check in order. Each check gets its own result — `PASS`,
`FAIL`, or `N/A` with a reason. Do not collapse checks together, and do not stop
early once you find a failure.

{{CHECKLIST}}

## 7. Constraints

{{CONSTRAINTS}}

## 8. Output Format

{{OUTPUT_FORMAT}}

---

## 9. Before You Answer

1. Every finding names the exact row ID, table, or cell it applies to. A finding
   that cannot be pointed at is not a finding.
2. Every finding quotes the artifact text and, where relevant, the source text it
   contradicts or fails to trace to.
3. You have reviewed the artifact as written. You have not corrected it, rewritten
   it, or filled its gaps — those are findings, not edits.
4. The verdict follows mechanically from the check results, using the rule in
   section 8. Do not soften a verdict because the artifact is mostly good, and do
   not fail an artifact for a defect you cannot point at.
5. If the artifact in section 4 was never attached or is unreadable, stop and
   report that as the sole finding with verdict `BLOCKED`. Do not audit from
   memory and do not reconstruct the artifact.
