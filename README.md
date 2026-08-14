# QA Prompt Pipeline

A six-stage prompt pipeline that takes any requirement — transaction, signup,
admin portal, reporting, anything — from raw business text through to audited
test cases, where **every stage is checked by an independent audit stage before
the next one is allowed to build on it**.

It is domain-agnostic by design: `framework/` knows nothing about any particular
feature, and a requirement is added by dropping one folder into `requirements/`.

The point of the structure: when the requirement changes, you edit three files in
one folder. Nothing else moves.

---

## The pipeline

```
                 requirements/<slug>/source.md
                            │
              ┌─────────────▼─────────────┐
   RA-nn      │  01 Requirement Analysis  │  produces 7 tables
              └─────────────┬─────────────┘
              ┌─────────────▼─────────────┐
   RAA-nn     │  02 Requirement Audit     │  ── verdict gates ─┐
              └─────────────┬─────────────┘                    │
              ┌─────────────▼─────────────┐                    │
   TS-nn      │  03 Test Scenarios        │  ◄─────────────────┘
              └─────────────┬─────────────┘
              ┌─────────────▼─────────────┐
   TSA-nn     │  04 Scenario Audit        │  ── verdict gates ─┐
              └─────────────┬─────────────┘                    │
              ┌─────────────▼─────────────┐                    │
   TC-nn      │  05 Test Cases            │  ◄─────────────────┘
              └─────────────┬─────────────┘
              ┌─────────────▼─────────────┐
   TCA-nn     │  06 Test Case Audit       │  release verdict
              └───────────────────────────┘
```

Each generation stage produces a deliverable. Each audit stage reviews the
deliverable against the original source, records findings with severities, and
writes a `verdict.json` that the next stage is gated on.

---

## Layout

```
run.py                      the assembler — you never edit this
pipeline.json               stage order

framework/                  FIXED. Identical for every requirement.
  skeletons/
    generation.md           shape of a producing prompt (9 sections)
    audit.md                shape of a reviewing prompt (9 sections)
  shared/
    role_qa_lead.md         producer persona
    role_qa_auditor.md      auditor persona
    constraints_grounding.md   universal "do not invent" rules
    constraints_audit.md       auditor discipline + severity scale
    conventions_ids.md         ID, status, and traceability conventions
    no_upstream.md             the "you are stage one" module
  stages/
    01_requirement_analysis/   stage.json + context_stage/task/constraints/output
    02_requirement_audit/      stage.json + context_stage/task/checklist/output
    03_test_scenarios/
    04_scenario_audit/
    05_test_cases/
    06_testcase_audit/

requirements/               THE ONLY THING THAT CHANGES PER REQUIREMENT
  _TEMPLATE/                copy this (via run.py new)
  <slug>/                   one folder per requirement
    subject.json            title + seq (seq becomes the -nn in every prompt ID)
    source.md               verbatim requirement text — the single ground truth
    context.md              what's in scope, who reviews it
    constraints_specific.md this domain's do-not-invent list

build/<slug>/               generated prompts — safe to delete and rebuild
artifacts/<slug>/<stage>/   where you save each stage's deliverable + verdict.json
```

`requirements/` ships with only `_TEMPLATE/` — there are no worked examples to
delete before you start.

---

## Running it

```bash
python3 run.py list                              # stages and requirements
python3 run.py new checkout --from ./raw_req.md  # scaffold a new requirement
python3 run.py build checkout --all              # assemble all six prompts
python3 run.py build checkout requirement_audit  # assemble just one
python3 run.py status checkout                   # what's built, what's signed off
```

The working loop for one stage:

1. `python3 run.py build <slug> <stage>`
2. Open `build/<slug>/<nn>_<stage>.prompt.md`, paste it into a fresh Claude
   conversation.
3. Save what comes back into `artifacts/<slug>/<stage>/` — both the `.xlsx` and
   the `.md` mirror the output format asks for.
4. Build and run the matching audit stage. Save its findings **and its
   `verdict.json`** into that stage's artifact folder.
5. If the verdict is `FAIL`, fix the artifact and re-audit before moving on.

The `.md` mirror in step 3 is what makes step 4 work without attachments: when
you build an audit prompt, `run.py` inlines any text artifact it finds in the
upstream folder directly into the prompt. Binary `.xlsx` files can't be inlined,
so the prompt tells the model to expect an attachment and to stop if it isn't
there — which is why saving both formats is worth the extra step.

---

## Adding a new requirement

```bash
python3 run.py new fund_transfer --from ./transfer_spec.md --title "Internal Fund Transfer"
```

Then fill in the three files it created and build. That's the whole process —
`framework/` is untouched.

| File | What goes in it |
|---|---|
| `source.md` | The requirement text **verbatim**. Don't tidy it, don't fix grammar, don't add the missing detail. Every audit checks generated content back against these exact words. |
| `context.md` | Two or three sentences of framing: what system, what channel, who reviews it. No requirements here — anything stated only here is treated as unsourced, by design. |
| `constraints_specific.md` | The values a model would most likely supply from experience for *this* domain. Payments: rounding, gateway timeouts, refund windows. Signup: mandatory fields, verification flow, age limits. Admin: role names, permission matrices, approval chains. |

`constraints_specific.md` is optional — the pipeline runs without it. Filling it
in is what makes the audits sharp, because it names the specific traps rather
than relying on the generic "don't invent anything" rule.

---

## Changing how a stage behaves

Each stage folder holds one file per concern, so you can change one thing without
touching the rest:

| Want to change | Edit |
|---|---|
| What the stage produces | `stages/<stage>/task.md` |
| What it must not do | `stages/<stage>/constraints.md` |
| The tables, columns, save path | `stages/<stage>/output.md` |
| What an audit checks | `stages/<stage>/checklist.md` |
| Framing for that stage | `stages/<stage>/context_stage.md` |
| Which modules fill which slot | `stages/<stage>/stage.json` |
| Section order across all stages | `framework/skeletons/*.md` |
| Rules that apply everywhere | `framework/shared/*.md` |

A change in `framework/shared/` or in a skeleton propagates to every requirement
and every stage at the next build. That's the leverage — and the reason those
files are worth being careful with.

### Adding a stage

Create `framework/stages/07_whatever/` with a `stage.json`, add the folder name
to `pipeline.json`, done. `run.py` reads stages as data and needs no changes.

`stage.json` maps every token in the chosen skeleton to a list of module files:

```json
{
  "key": "test_scenarios",
  "code": "TS",
  "title": "Test Scenario Derivation",
  "skeleton": "generation.md",
  "gated_on": "requirement_audit",
  "slots": {
    "ROLE":     ["@shared/role_qa_lead.md"],
    "CONTEXT":  ["@subject/context.md", "context_stage.md"],
    "UPSTREAM": ["@artifact/requirement_analysis", "@artifact/requirement_audit"]
  }
}
```

Path prefixes:

| Prefix | Resolves to |
|---|---|
| `@shared/x.md` | `framework/shared/x.md` |
| `@subject/x.md` | `requirements/<slug>/x.md` |
| `@artifact/<key>` | everything saved in `artifacts/<slug>/<key>/` |
| `x.md` | a file in this stage's own folder |
| trailing `?` | optional — skipped silently if absent |

Lists concatenate in order, which is how a stage layers generic constraints,
stage constraints, and the requirement's own do-not-invent list into one section.

Slots are validated at build time: a skeleton token with no module behind it is a
hard error naming the file to fix, so a half-wired stage can't quietly produce a
prompt with a hole in it.

---

## Design rules worth keeping

These are the decisions the structure exists to enforce. If you edit the
framework, edit around them.

**The source is the only ground truth.** Every stage quotes it, every audit
checks against it. Improving the text in `source.md` makes the improvement
untraceable, which is why the template tells you not to.

**A stated gap is a correct result; an invented value is a defect.** Every stage
has somewhere to put the things the source doesn't say — gap tables, blocked
scenarios, deliberate exclusions, the placeholder register. The pipeline never
forces a model to choose between filling a hole and leaving one silently.

**Audits report, they don't fix.** An audit that corrects the artifact hides the
fact that the process produced a wrong one. Findings name a row ID, quote the
text, and state the required correction — someone else applies it.

**Verdicts are mechanical.** `FAIL` on any critical, `PASS_WITH_FINDINGS` on any
major, `PASS` otherwise, `BLOCKED` if the artifact never arrived. No discretion,
so an artifact can't be talked into passing.

**Stages don't blur.** Scenarios describe intent, test cases describe execution.
Each audit checks for altitude drift in both directions, because that's the
failure that quietly destroys traceability.

**Every file documents itself.** Skeletons and modules carry their notes in HTML
comments, which `run.py` strips at build time — so the maintainer guidance never
reaches the model.
