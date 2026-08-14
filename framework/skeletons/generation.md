<!--
GENERATION SKELETON — do not edit per requirement, and do not edit per stage.

This file defines only the SHAPE of a producing prompt: which sections exist and
in what order. Every {{TOKEN}} is filled by run.py from the stage's stage.json.

Used by stages that PRODUCE a deliverable (requirement analysis, test scenarios,
test cases). Stages that REVIEW a deliverable use audit.md instead.

Slots this skeleton requires:
  ROLE           who is doing the work and what they are accountable for
  CONTEXT        what system/feature is in scope
  SOURCE         the verbatim requirement text — the single ground truth
  UPSTREAM       the signed-off artifact this stage builds on (or the
                 shared "no upstream" module for the first stage)
  TASK           what to produce
  CONSTRAINTS    what must not be invented, merged, or skipped
  OUTPUT_FORMAT  exact tables, columns, IDs, and save path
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

Everything below this line, and nothing else, is the ground truth for this
requirement. If a fact is not here or in the upstream artifact in section 4, it
does not exist for the purposes of this task.

{{SOURCE}}

## 4. Upstream Input

{{UPSTREAM}}

## 5. Task

{{TASK}}

## 6. Constraints

{{CONSTRAINTS}}

## 7. Output Format

{{OUTPUT_FORMAT}}

---

## 8. Before You Answer

Run this check on your own draft and fix anything it catches:

1. Every row you are about to emit traces to a quoted line in section 3, or to a
   specific ID in the section 4 artifact. Rows that trace to neither must be
   deleted, not softened.
2. No threshold, limit, duration, count, permission, or state name appears in
   your output unless it appears in section 3 or 4 verbatim.
3. Every unresolved item carries status `OPEN`, and every ID follows the pattern
   given in section 7.
4. You have not produced work belonging to a later stage of the pipeline.

If a constraint in section 6 makes part of the task in section 5 impossible,
say so explicitly in your answer rather than filling the gap with a plausible
value. A stated gap is a correct result; an invented value is a defect.
