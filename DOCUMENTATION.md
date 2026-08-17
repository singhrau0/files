# QA Prompt Pipeline — Complete User Guide

A practical, end-to-end manual for the six-stage QA prompt pipeline in this
repository: what it is, what you are allowed to change, what you must never
change, the exact order things execute in, and how to run every step.

Read section 1 and section 4 and you can use the tool. Everything after that is
reference.

---

## Table of contents

1. [What this repository actually is](#1-what-this-repository-actually-is)
2. [Prerequisites and install](#2-prerequisites-and-install)
3. [The mental model: three layers](#3-the-mental-model-three-layers)
4. [Quick start — your first run in ten minutes](#4-quick-start--your-first-run-in-ten-minutes)
5. [Directory map — what each file is for](#5-directory-map--what-each-file-is-for)
6. [Command reference](#6-command-reference)
7. [The execution flow in full](#7-the-execution-flow-in-full)
8. [Stage-by-stage reference](#8-stage-by-stage-reference)
9. [Verdicts and gating — how the pipeline polices itself](#9-verdicts-and-gating--how-the-pipeline-polices-itself)
10. [What you may change, what you should change, what you must not](#10-what-you-may-change-what-you-should-change-what-you-must-not)
11. [How the builder assembles a prompt (internals)](#11-how-the-builder-assembles-a-prompt-internals)
12. [`stage.json` reference](#12-stagejson-reference)
13. [Extending the pipeline](#13-extending-the-pipeline)
14. [Troubleshooting — every message the tool can print](#14-troubleshooting--every-message-the-tool-can-print)
15. [Gotchas worth knowing before they bite](#15-gotchas-worth-knowing-before-they-bite)
16. [FAQ](#16-faq)
17. [Glossary](#17-glossary)

---

## 1. What this repository actually is

This is **a prompt builder, not a test generator.** It does not call any AI
model, does not need an API key, and does not go on the network. `run.py`
assembles Markdown prompt files out of small reusable text modules. You paste
those prompts into an AI assistant yourself, and you save what comes back.

It exists to solve one problem: when you ask a model to turn a business
requirement into test cases in a single conversation, the model quietly invents
the details the requirement forgot to state — a timeout, a retry count, a role
name, an error message — and a tester downstream treats the invention as an
agreed business rule.

The pipeline attacks that in three ways:

- **The source text is the only ground truth.** Every stage is told to trace each
  row it emits back to a quoted sentence in the requirement.
- **Every producing stage is followed by an independent audit stage.** The audit
  reviews the artifact against the source and a fixed checklist, and it is
  explicitly forbidden to fix what it finds.
- **Audits record a machine-readable verdict** that the next stage is gated on,
  so a rejected artifact cannot silently become the foundation of the next one.

Six stages, alternating produce → audit → produce → audit → produce → audit.

| # | Stage | Code | Kind | Produces |
|---|---|---|---|---|
| 01 | Requirement Analysis | `RA` | generation | 7 tables: requirements, NFRs, gaps, assumptions, ambiguities, risks, questions |
| 02 | Requirement Audit | `RAA` | audit | Check results, findings, source coverage, verdict |
| 03 | Test Scenarios | `TS` | generation | Scenarios, coverage matrix, deliberate exclusions |
| 04 | Scenario Audit | `TSA` | audit | Check results, findings, independent coverage verification, verdict |
| 05 | Test Cases | `TC` | generation | Test cases, steps, traceability matrix, placeholder register |
| 06 | Test Case Audit | `TCA` | audit | Check results, findings, end-to-end traceability, data safety review, release verdict |

It is domain-agnostic. `framework/` contains nothing about payments, signup,
admin portals, or any other feature. A new requirement is one new folder.

---

## 2. Prerequisites and install

| Requirement | Detail |
|---|---|
| Python | 3.9 or newer (verified working on 3.10.11). Uses only the standard library. |
| Dependencies | **None.** No `pip install`, no virtualenv, no `requirements.txt`. |
| Network | Not used. Everything is local file assembly. |
| An AI assistant | Anything you can paste a long Markdown prompt into and attach a file to. |
| A spreadsheet tool | Optional but recommended, for saving the `.xlsx` deliverables. |

Install is: have the folder, `cd` into it.

```bash
cd /path/to/files
python3 run.py list
```

If that prints the six stages, you are ready. Run every command from the
repository root — `run.py` resolves all its paths relative to its own location,
so it is safe to call by absolute path too, but the printed paths are relative to
the root.

---

## 3. The mental model: three layers

Everything in the repo belongs to exactly one of three layers, and **only the
third one changes when you take on a new requirement.**

```
   LAYER 1   framework/skeletons/     the SHAPE of a prompt
             ─────────────────────    Which sections exist, in what order.
                                      Two files. Rarely touched.
                       │
                       ▼
   LAYER 2   framework/stages/        what FILLS the shape, per stage
             ─────────────────────    Task, constraints, checklist, output format.
                                      Fixed across all requirements.
                       │
                       ▼
   LAYER 3   requirements/<slug>/     the ONLY per-requirement content
             ─────────────────────    Source text, context, do-not-invent list.
                                      One folder per requirement. This is your job.
                       │
                       ▼
             run.py assembles them  →  build/<slug>/<stage>.prompt.md
```

A stage is **data, not code.** `framework/stages/<n>_<key>/stage.json` names a
skeleton and maps every slot token in that skeleton to one or more module files.
Adding a stage means adding a folder and one line in `pipeline.json`. `run.py`
never changes.

Two more directories exist for output:

- `build/<slug>/` — the assembled prompts. **Disposable.** Delete and rebuild
  freely; nothing you care about lives here.
- `artifacts/<slug>/<stage_key>/` — where **you** save what the model returns.
  **Precious.** This is the real work product, and it is also the input the next
  stage reads.

---

## 4. Quick start — your first run in ten minutes

### Step 1 — See what exists

```bash
python3 run.py list
```

```
Stages (pipeline order):

  RA   requirement_analysis   Source-Grounded Requirement Analysis
  RAA  requirement_audit      Requirement Analysis Audit
  TS   test_scenarios         Test Scenario Derivation  [needs requirement_audit signed off]
  TSA  scenario_audit         Test Scenario Audit
  TC   test_cases             Test Case Generation  [needs scenario_audit signed off]
  TCA  testcase_audit         Test Case Audit

Requirements:

  (none yet — run: python run.py new <slug>)
```

The repository ships with **no worked examples** — there is nothing to delete
before you start.

### Step 2 — Create a requirement folder

```bash
python3 run.py new fund_transfer --from ./transfer_spec.md --title "Internal Fund Transfer"
```

```
copied ./transfer_spec.md -> requirements/fund_transfer/source.md
created requirements/fund_transfer  (seq 01)

Next, fill in these three files — nothing else needs to change:
  requirements/fund_transfer/source.md
  requirements/fund_transfer/context.md
  requirements/fund_transfer/constraints_specific.md

Then: python run.py build fund_transfer --all
```

`--from` and `--title` are both optional. Without `--from`, `source.md` is left
as the template for you to paste into. Without `--title`, the title is derived
from the slug (`fund_transfer` → `Fund Transfer`).

The `seq` is assigned automatically — the lowest unused two-digit number. It
becomes the numeric half of every prompt ID for this requirement: seq `01` gives
`RA-01`, `RAA-01`, `TS-01`, and so on.

### Step 3 — Fill in the three files

This is the only content authoring the pipeline asks of you.

| File | What goes in it | Required? |
|---|---|---|
| `source.md` | The requirement text **verbatim**. | Yes |
| `context.md` | Two or three sentences of framing. | Yes |
| `constraints_specific.md` | This domain's do-not-invent list. | Optional but strongly recommended |

Delete the `<!-- TEMPLATE:UNFILLED ... -->` comment block at the top of each file
once you have filled it in. That marker is what triggers the "still the unedited
template" warning at build time. Section 5 explains exactly what belongs in each
file, and section 10 explains why the rules about `source.md` are strict.

### Step 4 — Build the prompts

```bash
python3 run.py build fund_transfer --all
```

```
built  build/fund_transfer/01_requirement_analysis.prompt.md
built  build/fund_transfer/02_requirement_audit.prompt.md
built  build/fund_transfer/03_test_scenarios.prompt.md
built  build/fund_transfer/04_scenario_audit.prompt.md
built  build/fund_transfer/05_test_cases.prompt.md
built  build/fund_transfer/06_testcase_audit.prompt.md
```

You will also see warnings about missing upstream verdicts. That is expected on a
first build — nothing has been audited yet. Warnings never stop a build.

In practice you rarely need `--all`. Building one stage at a time is the honest
workflow, because stages 02 onward are only complete once the artifact they read
actually exists on disk. See section 7.

### Step 5 — Run stage 01

1. Open `build/fund_transfer/01_requirement_analysis.prompt.md`.
2. Copy the **whole file** and paste it into a fresh AI conversation. Fresh
   matters: the prompt explicitly tells the model it has no upstream input, and a
   conversation carrying earlier context about this requirement violates that.
3. Save what comes back into `artifacts/fund_transfer/requirement_analysis/` —
   **both** the `.xlsx` and the `.md` mirror the output format asks for.

Note the artifact folder is named by the stage **key** (`requirement_analysis`),
not the directory name (`01_requirement_analysis`). `run.py build` creates these
folders for you, so they are already sitting there empty.

### Step 6 — Run the audit

```bash
python3 run.py build fund_transfer requirement_audit
```

Rebuild **after** saving the artifact. The build inlines whatever text files it
finds in `artifacts/fund_transfer/requirement_analysis/` directly into section 4
of the audit prompt. Build it before saving and section 4 will contain a "NOT YET
ATTACHED" placeholder instead.

Paste the audit prompt, and save its output into
`artifacts/fund_transfer/requirement_audit/` — the workbook, the `.md` mirror,
**and the `verdict.json`**. The `verdict.json` is what the pipeline reads.

### Step 7 — Check where you are

```bash
python3 run.py status fund_transfer
```

```
Internal Fund Transfer  (fund_transfer, seq 01)

  STAGE                    PROMPT   ARTIFACT   VERDICT
  requirement_analysis     built    2 file(s)  -
  requirement_audit        built    3 file(s)  PASS_WITH_FINDINGS
  test_scenarios           built    -          -
  scenario_audit           built    -          -
  test_cases               built    -          -
  testcase_audit           built    -          -
```

### Step 8 — Repeat for stages 03–06

Same loop: build, paste, save, build the audit, paste, save the verdict. If a
verdict is `FAIL`, fix the artifact and re-audit before continuing.

---

## 5. Directory map — what each file is for

```
run.py                          the assembler — you never edit this
pipeline.json                   stage order (one array of folder names)
README.md                       short overview
DOCUMENTATION.md                this file

framework/                      FIXED. Identical for every requirement.
  skeletons/
    generation.md               shape of a producing prompt (8 sections)
    audit.md                    shape of a reviewing prompt (9 sections)
  shared/
    role_qa_lead.md             producer persona
    role_qa_auditor.md          auditor persona (independence rules)
    constraints_grounding.md    universal "do not invent" rules
    constraints_audit.md        auditor discipline + the severity scale
    conventions_ids.md          ID, status, and traceability conventions
    no_upstream.md              the "you are stage one" module
  stages/
    01_requirement_analysis/    stage.json context_stage.md task.md constraints.md output.md
    02_requirement_audit/       stage.json context_stage.md task.md checklist.md  output.md
    03_test_scenarios/          stage.json context_stage.md task.md constraints.md output.md
    04_scenario_audit/          stage.json context_stage.md task.md checklist.md  output.md
    05_test_cases/              stage.json context_stage.md task.md constraints.md output.md
    06_testcase_audit/          stage.json context_stage.md task.md checklist.md  output.md

requirements/                   THE ONLY THING THAT CHANGES PER REQUIREMENT
  _TEMPLATE/                    copied by 'run.py new' — edit only to change defaults
    subject.json
    source.md
    context.md
    constraints_specific.md
  <slug>/                       one folder per requirement

build/<slug>/                   generated prompts — safe to delete and rebuild
artifacts/<slug>/<stage_key>/   where YOU save each deliverable + verdict.json
```

### The framework files, one by one

| File | Role in the assembled prompt |
|---|---|
| `skeletons/generation.md` | Section order for producing stages, plus the closing self-check ("every row traces to a quoted line", "no threshold appears unless it appears verbatim"). |
| `skeletons/audit.md` | Section order for reviewing stages, plus the closing self-check ("every finding names a row ID", "you have not corrected it", "verdict follows mechanically"). |
| `shared/role_qa_lead.md` | The producer persona: a thin traceable deliverable beats a complete-looking one containing an invented threshold. |
| `shared/role_qa_auditor.md` | The auditor persona: report defects, do not fix them; judge against the source as written, not against good practice; an absent defect is not a finding. |
| `shared/constraints_grounding.md` | The universal rules every producing stage inherits: no invented values, vague qualifiers become gaps, never merge confirmed items with assumptions, mark unresolved items `OPEN`, quote source verbatim. |
| `shared/constraints_audit.md` | Auditor discipline plus the fixed three-level severity scale (`CRITICAL` / `MAJOR` / `MINOR`) and the rule that you may not adjust severity to influence a verdict. |
| `shared/conventions_ids.md` | `<PREFIX>-<NN>` ID format, never reuse or renumber IDs, child-references-parent traceability direction, the four status values, one item per row. |
| `shared/no_upstream.md` | Used only by stage 01. States there is no upstream artifact and forbids drawing on earlier analysis from a previous conversation. |

### The per-stage files, by name

Every stage folder holds one file per concern, so you can change one thing
without disturbing the rest.

| File | Contains |
|---|---|
| `stage.json` | The wiring: key, code, title, skeleton, gating, and which modules fill which slot. |
| `context_stage.md` | Framing for this stage specifically — why it matters and what it gates. Concatenated after the requirement's own `context.md`. |
| `task.md` | What the stage must produce, as a numbered list. |
| `constraints.md` | *(generation stages)* What this stage in particular must not do. |
| `checklist.md` | *(audit stages)* The ten numbered checks, each independently `PASS` / `FAIL` / `N/A`. |
| `output.md` | The exact tables, columns, ID patterns, save paths, and — for audits — the verdict rule and the `verdict.json` shape. |

### The requirement files, in detail

**`source.md` — the single most important file in the repository.**

Paste the requirement text exactly as the business wrote it. Do not tidy it, do
not expand abbreviations, do not fix grammar, and do not add the detail you know
is missing. Every audit checks generated content back against these exact words,
so improving the text here makes the improvement untraceable — and an audit
cannot tell the difference between a fact the business stated and a fact you
helpfully added.

Anything you know but that is not written down belongs in `context.md`.

**`context.md` — framing, not requirements.**

Two or three sentences: the kind of system, the channel (web / mobile / API /
back office), the users involved, and who reviews the deliverable. It must not
contain requirements. Anything stated only here is treated as unsourced by the
audit stages — that is deliberate, not a bug.

**`constraints_specific.md` — this domain's do-not-invent list.**

The generic grounding rules already apply automatically. This file names the
specific values a model is most likely to supply from experience for *this*
domain. One line per trap, in the form "Do not invent &lt;thing&gt;".

| Domain | Typical traps |
|---|---|
| Payments | currency rounding, gateway timeouts, retry counts, refund windows, settlement timing, fee structures, limits |
| Signup | mandatory fields, verification flow, uniqueness rules, age limits, consent capture, duplicate handling |
| Admin portal | role names, permission matrices, approval chains, audit retention, bulk-action limits, impersonation rules |
| Search / report | default sort, page sizes, result caps, filter precedence, export formats, data freshness |

This file is **optional** — every `stage.json` marks it with a trailing `?`, so
the pipeline runs without it. Filling it in is what makes the audits sharp,
because it names the specific traps rather than relying on the generic "don't
invent anything" rule.

**`subject.json` — identity.**

```json
{
  "seq": "01",
  "slug": "fund_transfer",
  "title": "Internal Fund Transfer",
  "owner": "",
  "notes": "..."
}
```

`seq` and `slug` are written by `run.py new`; `title` comes from `--title`. Edit
`title` and `owner` freely. Changing `seq` after work has started changes every
prompt ID, which desynchronises the IDs already written into your saved
artifacts — so pick it once and leave it.

---

## 6. Command reference

All four commands take the form `python3 run.py <command> [args]`.

### `list`

```bash
python3 run.py list
```

Shows every stage in pipeline order with its code, key, title, and gating, then
every requirement folder with its seq and title. Requirement folders beginning
with `_` (such as `_TEMPLATE`) are hidden. A folder with an unreadable
`subject.json` is listed as `(invalid subject.json)` rather than crashing the
command.

### `new`

```bash
python3 run.py new <slug> [--from <file>] [--title "<name>"]
```

| Argument | Effect |
|---|---|
| `<slug>` | Folder name under `requirements/`. Use lowercase with underscores. This is also the folder name used under `build/` and `artifacts/`. |
| `--from <file>` | Copies that file's contents into `source.md`, replacing the template. |
| `--title "<name>"` | Human-readable title used in every prompt header. Defaults to the slug with underscores and hyphens turned into spaces and title-cased. |

What it does: copies `requirements/_TEMPLATE/` to `requirements/<slug>/`, scans
every existing `subject.json` for used `seq` values, assigns the lowest unused
number from `01` to `99`, and writes the updated `subject.json`.

It **refuses to overwrite an existing folder** — `run.py new` on a slug that
already exists is an error, not a reset. To start over, delete the folder
yourself first.

### `build`

```bash
python3 run.py build <slug> <stage>       # one stage
python3 run.py build <slug> --all         # every stage in pipeline order
```

`<stage>` is matched flexibly, so all three of these are the same command:

```bash
python3 run.py build fund_transfer requirement_audit       # by key
python3 run.py build fund_transfer 02_requirement_audit    # by directory name
python3 run.py build fund_transfer RAA                     # by code (case-insensitive)
```

`build` with neither a stage nor `--all` is an argument error.

Each build writes `build/<slug>/<dirname>.prompt.md` — overwriting any previous
version without asking — and creates the empty `artifacts/<slug>/<key>/` folder
so you have somewhere to save the result.

**Builds are cheap and non-destructive to your artifacts.** Rebuild as often as
you like; the only thing that changes is the file in `build/`.

### `status`

```bash
python3 run.py status <slug>
```

Prints one row per stage:

| Column | Meaning |
|---|---|
| `STAGE` | The stage key. |
| `PROMPT` | `built` if `build/<slug>/<dirname>.prompt.md` exists, else `-`. |
| `ARTIFACT` | How many non-hidden files you have saved into `artifacts/<slug>/<key>/`, else `-`. |
| `VERDICT` | The `verdict` field from that folder's `verdict.json`, or `-` if there is none. `UNREADABLE` means the file exists but is not valid JSON. |

`status` reports what is on disk. It does not verify that the artifact is any
good — that is what the audit stages are for.

---

## 7. The execution flow in full

### The loop, for any one stage

```
  ┌─────────────────────────────────────────────────────────────────┐
  │  1. BUILD     python3 run.py build <slug> <stage>               │
  │               → build/<slug>/<nn>_<stage>.prompt.md             │
  ├─────────────────────────────────────────────────────────────────┤
  │  2. READ      Open the prompt. Skim section 3 (source) and      │
  │               section 4 (upstream). If section 4 says           │
  │               "NOT YET ATTACHED", stop — save the upstream      │
  │               artifact first, then rebuild.                     │
  ├─────────────────────────────────────────────────────────────────┤
  │  3. PASTE     Whole file → a FRESH AI conversation.             │
  │               Attach any .xlsx the prompt asks for.             │
  ├─────────────────────────────────────────────────────────────────┤
  │  4. SAVE      Everything the output format lists, into          │
  │               artifacts/<slug>/<stage_key>/                     │
  │               Both the .xlsx AND the .md mirror.                │
  │               Audits: plus verdict.json.                        │
  ├─────────────────────────────────────────────────────────────────┤
  │  5. VERIFY    python3 run.py status <slug>                      │
  └─────────────────────────────────────────────────────────────────┘
```

### The full six-stage sequence

```
 requirements/<slug>/source.md
            │
 ┌──────────▼──────────────┐
 │ 01 Requirement Analysis │  RA-nn   produces 7 tables
 └──────────┬──────────────┘          → artifacts/<slug>/requirement_analysis/
            │
 ┌──────────▼──────────────┐
 │ 02 Requirement Audit    │  RAA-nn  reads the analysis + the source
 └──────────┬──────────────┘          → verdict.json  ──── gates ───┐
            │                                                        │
 ┌──────────▼──────────────┐                                        │
 │ 03 Test Scenarios       │  TS-nn   ◄─────────────────────────────┘
 └──────────┬──────────────┘          reads analysis + audit verdict
            │                         → artifacts/<slug>/test_scenarios/
 ┌──────────▼──────────────┐
 │ 04 Scenario Audit       │  TSA-nn  reads scenarios + analysis + source
 └──────────┬──────────────┘          → verdict.json  ──── gates ───┐
            │                                                        │
 ┌──────────▼──────────────┐                                        │
 │ 05 Test Cases           │  TC-nn   ◄─────────────────────────────┘
 └──────────┬──────────────┘          reads analysis + scenarios + audit
            │                         → artifacts/<slug>/test_cases/
 ┌──────────▼──────────────┐
 │ 06 Test Case Audit      │  TCA-nn  reads the WHOLE chain
 └─────────────────────────┘          → release verdict
```

Notice the audit stages read progressively more: stage 04 judges scenarios
against both the source and the signed-off analysis; stage 06 judges test cases
against the source, the analysis, **and** the scenarios. The last audit is the
last reader who can catch an invented value before it reaches a tester.

### What to do at each step, in order

| # | You run | You paste | You save into `artifacts/<slug>/…` |
|---|---|---|---|
| 1 | `build <slug> requirement_analysis` | `01_requirement_analysis.prompt.md` | `requirement_analysis/` — `RA-nn_Requirement_Analysis.xlsx` + `.md` |
| 2 | `build <slug> requirement_audit` | `02_requirement_audit.prompt.md` | `requirement_audit/` — `RAA-nn_Requirement_Audit.xlsx` + `.md` + **`verdict.json`** |
| 3 | `build <slug> test_scenarios` | `03_test_scenarios.prompt.md` | `test_scenarios/` — `TS-nn_Test_Scenarios.xlsx` + `.md` |
| 4 | `build <slug> scenario_audit` | `04_scenario_audit.prompt.md` | `scenario_audit/` — `TSA-nn_Scenario_Audit.xlsx` + `.md` + **`verdict.json`** |
| 5 | `build <slug> test_cases` | `05_test_cases.prompt.md` | `test_cases/` — `TC-nn_Test_Cases.xlsx` + `.md` |
| 6 | `build <slug> testcase_audit` | `06_testcase_audit.prompt.md` | `testcase_audit/` — `TCA-nn_TestCase_Audit.xlsx` + `.md` + **`verdict.json`** |

`nn` is your requirement's `seq`. The exact filenames are printed inside each
prompt's output-format section, already filled in with the right IDs and paths —
you never have to work them out.

### Why you must save both `.xlsx` and `.md`

This is the single most important operational habit in the whole workflow.

When you build an audit prompt, `run.py` walks the upstream artifact folder and
**inlines every text file it finds directly into the prompt**. That is what makes
the audit work without you attaching anything. Binary `.xlsx` files cannot be
inlined, so for those the prompt instead tells the model to expect an attachment
and to stop and say so if it is not there.

So:

- Save the `.md` mirror → the audit prompt carries the artifact inside it, and
  you can just paste and go.
- Save only the `.xlsx` → you must remember to attach the workbook every time,
  and an audit run without it will (correctly) refuse to proceed and return
  verdict `BLOCKED`.

The `.md` mirror costs you one extra save and removes an entire class of mistake.

### Ordering rule you cannot shortcut

**Build each stage after its upstream artifact is saved, not before.**

`run.py build --all` on a fresh requirement produces six files, but stages 02–06
will each contain a "NOT YET ATTACHED" placeholder where the upstream artifact
should be, because those artifacts do not exist yet. That is fine as a preview —
it is useless as a prompt. Rebuild each stage at the moment you are ready to run
it.

---

## 8. Stage-by-stage reference

### Stage 01 — Requirement Analysis (`RA`)

**Skeleton:** `generation.md` · **Gated on:** nothing (first stage) ·
**Upstream:** `@shared/no_upstream.md`

Analyses the source into seven tables, one item per row:

| Table | Columns |
|---|---|
| 1 Confirmed Requirements | `Requirement ID \| Type \| Requirement \| Actor \| Source Evidence \| Status` |
| 2 Non-Functional Statements | `NFR ID \| Original Statement \| Category \| Testable Now? \| Missing Measurement \| Status` |
| 3 Gaps | `Gap ID \| Category \| Missing Decision \| Business/Testing Impact \| Priority \| Status` |
| 4 Assumptions | `Assumption ID \| Assumption \| Why It May Seem Reasonable \| Risk If Incorrect \| Status` |
| 5 Ambiguities | `Ambiguity ID \| Original Phrase \| Possible Interpretations \| Required Decision` |
| 6 Risks | `Risk ID \| Risk \| Cause \| Potential Impact \| Related Gap` |
| 7 Initial Clarification Questions | `Question ID \| Category \| Question \| Suggested Stakeholder \| Priority \| Status` |

Key rules it enforces: `Source Evidence` is a verbatim quote in quotation marks,
never a paraphrase. A requirement is confirmed only if a **single** source
sentence states it — if it takes two sentences plus an inference, it is an
assumption. Actors are named only if the source names them. Every sentence of the
source must appear in *some* table; a sentence in no table is an omission. No
cell is left empty — unknowns are written `NONE` or `NOT STATED IN SOURCE`.

**Run it in a genuinely fresh conversation.** The prompt tells the model not to
draw on any earlier analysis of this requirement, including its own from a
previous chat.

### Stage 02 — Requirement Audit (`RAA`)

**Skeleton:** `audit.md` · **Audits:** `requirement_analysis` ·
**Verdict gates:** stage 03

Ten checks: traceability, no invention, source coverage, vagueness handling,
table separation, status discipline, ID integrity, stage boundary, atomicity,
completeness of cells.

Outputs four tables — check results, findings, **source coverage** (one row per
source sentence, quoted verbatim, in source order), and the verdict — plus
`verdict.json`.

The source coverage table is the one that catches silent omission, and the task
is explicit about how to build it: walk the **source** sentence by sentence
looking for rows that account for each one. Walking the artifact and looking for
matching source makes missing sentences invisible.

### Stage 03 — Test Scenarios (`TS`)

**Skeleton:** `generation.md` · **Gated on:** `requirement_audit` ·
**Upstream:** requirement analysis + requirement audit

Three tables: scenarios (`SC-nn`), a coverage matrix, and deliberate exclusions.

`Type` is one of `POSITIVE`, `NEGATIVE`, `BOUNDARY`, `ALTERNATE`, `PERMISSION`.
`Status` is `READY` or `BLOCKED`.

The disciplines that matter here: scenarios state **intent, not execution** — no
steps, no field-level data, no UI text, no selectors. Every scenario traces to at
least one upstream ID; one that covers nothing is deleted, not justified. A
negative scenario whose expected outcome is not stated anywhere is an *invented*
scenario. Where an `OPEN` gap prevents a definite expected outcome, you still
write the scenario, mark it `BLOCKED`, and name the `GAP-nn` — that is how open
decisions stay visible instead of being quietly resolved.

The **deliberate exclusions** table is where you record things a reader might
expect to see tested but the source never defined — timeouts, retention rules,
limits. It is how you demonstrate the omission was a decision rather than an
oversight.

### Stage 04 — Scenario Audit (`TSA`)

**Skeleton:** `audit.md` · **Audits:** `test_scenarios` · **Verdict gates:** stage 05

Ten checks: requirement coverage, coverage matrix accuracy, no orphan scenarios,
no invented behaviour, blocked rows respected, gaps preserved, type discipline,
no duplication, altitude, atomicity.

Its distinguishing output is **independent coverage verification**: the auditor
must not trust the artifact's own coverage matrix, but rebuild it by walking the
requirement analysis requirement by requirement, then report every mismatch. A
coverage matrix that overstates coverage is a critical defect, because every
later stage trusts it.

### Stage 05 — Test Cases (`TC`)

**Skeleton:** `generation.md` · **Gated on:** `scenario_audit` ·
**Upstream:** analysis + scenarios + scenario audit

Four tables: test cases (`TC-nn`), test steps, a traceability matrix, and the
**placeholder register**.

This is the stage where invented detail is most tempting, because a step needs
concrete data to be runnable and the source rarely supplies it. The rule:
**placeholder data that is clearly marked is correct; plausible data presented as
real is not.** Every value the source does not supply is written
`<PLACEHOLDER: valid customer email>` — never as a realistic-looking literal,
because a realistic literal is indistinguishable from a real requirement to the
next reader.

Also forbidden: invented UI text, error wording, field labels, screen names,
status codes, environment or browser requirements, and any automation code,
selectors, or API payloads. These are manual test cases. Every step must be
independently executable and observable — no step may say "verify the feature
works" and defer the judgement to the tester.

`Chain Status` in the traceability matrix is `COMPLETE`, `BLOCKED` (chain stops
at a named gap), or `BROKEN` (a link is missing with no recorded reason — which
you report rather than leave).

The **placeholder register** lists every distinct placeholder exactly once, with
what the business must supply. It is the handover list for whoever prepares the
test data.

### Stage 06 — Test Case Audit (`TCA`)

**Skeleton:** `audit.md` · **Audits:** `test_cases` · **The final gate**

Ten checks: scenario coverage, parentage, expected-result traceability, no
invented data, no invented interface detail, executability, precondition
completeness, traceability matrix accuracy, placeholder register completeness,
altitude and hygiene.

Five tables, including two unique to this stage:

- **End-to-end traceability verification** — the auditor rebuilds the whole chain
  from requirement → scenario → test case → step-level expected result.
- **Data safety review** — one row per concrete value that is neither sourced nor
  marked as a placeholder. These are exactly the values a tester would otherwise
  treat as agreed requirements. An empty table here is a strong result, and the
  prompt asks the auditor to say so explicitly rather than leave it blank.

It closes with a plain-language release statement: what a tester can safely run
today, what is waiting on a business decision, and which gap IDs must close
before the blocked cases become executable.

---

## 9. Verdicts and gating — how the pipeline polices itself

### The severity scale (fixed, in `shared/constraints_audit.md`)

| Severity | Means |
|---|---|
| `CRITICAL` | Content not traceable to source — an invented rule, threshold, or permission — or a wrong statement that will propagate downstream. |
| `MAJOR` | A source statement is not covered at all, tables are merged or mis-scoped, or an unresolved item is not marked `OPEN`. |
| `MINOR` | ID format, ordering, wording, or column-discipline problems that do not change meaning. |

Auditors are explicitly forbidden from adjusting a severity to influence a
verdict. Assign severity from the defect, then let the rule decide the outcome.

### The verdict rule (identical in all three audit stages)

| Verdict | Condition |
|---|---|
| `FAIL` | One or more `CRITICAL` findings. |
| `PASS_WITH_FINDINGS` | No `CRITICAL`, one or more `MAJOR`. |
| `PASS` | No `CRITICAL` and no `MAJOR`. |
| `BLOCKED` | The artifact was not supplied or could not be read. |

No discretion. An artifact cannot be talked into passing.

### `verdict.json` — the machine-readable gate

Every audit stage writes this to `artifacts/<slug>/<stage_key>/verdict.json`:

```json
{
  "stage": "requirement_audit",
  "prompt_id": "RAA-01",
  "verdict": "PASS | PASS_WITH_FINDINGS | FAIL | BLOCKED",
  "counts": { "critical": 0, "major": 0, "minor": 0 },
  "blocked_ids": [],
  "date": "2026-08-14"
}
```

`blocked_ids` lists the artifact rows a downstream stage must not build on. The
next generation stage is told to reference them as `BLOCKED` rather than produce
`READY` work from them.

**This file must actually be saved.** It is what `run.py status` reports and what
`run.py build` checks. If the model returns the JSON inline in its answer, copy it
into the file yourself.

### What gating does and does not do

`gated_on` in a `stage.json` makes `run.py build` look up the named stage's
verdict and print a warning:

| Situation | Message |
|---|---|
| No `verdict.json` found | `warning: test_scenarios normally follows a signed-off 'requirement_audit'; no verdict.json found there yet.` |
| Verdict is `FAIL` | `warning: upstream audit 'requirement_audit' recorded verdict FAIL. Fix the upstream artifact before trusting this stage.` |

**These are warnings, not blocks.** The build still succeeds and still writes the
prompt. The gate is a discipline the process enforces, not a lock the tool
enforces — deliberately, because sometimes you need to build a prompt to inspect
it. But if you paste a downstream prompt built on a `FAIL`, you are building on
an artifact an independent audit rejected.

**On `FAIL`:** fix the upstream artifact, re-run the audit, save the new verdict,
then rebuild downstream. `PASS_WITH_FINDINGS` means you may proceed, but the
findings are real and the blocked IDs must be respected.

---

## 10. What you may change, what you should change, what you must not

### The three-zone rule

| Zone | Files | Guidance |
|---|---|---|
| 🟢 **Yours** | `requirements/<slug>/*` | Edit freely. This is your content. |
| 🟡 **Tunable** | `framework/stages/*`, `framework/shared/*`, `framework/skeletons/*`, `pipeline.json`, `requirements/_TEMPLATE/*` | Edit deliberately. Changes here hit **every requirement** at the next build. |
| 🔴 **Leave alone** | `run.py` | The assembler. Adding stages and changing behaviour never requires touching it. |

Also effectively read-only in practice: `build/` (regenerated, never hand-edited
— your edit disappears at the next build) and `artifacts/` (append-only work
product; edit an artifact only to apply an audit's required corrections, then
re-audit).

### What you *should* change, for every new requirement

Exactly three files, in one folder:

```
requirements/<slug>/source.md                  ← paste verbatim
requirements/<slug>/context.md                 ← 2–3 sentences of framing
requirements/<slug>/constraints_specific.md    ← this domain's traps
```

Plus `title` and `owner` in `subject.json` if you want. Nothing in `framework/`
moves.

### Changing how a stage behaves

| Want to change | Edit | Blast radius |
|---|---|---|
| What a stage produces | `framework/stages/<stage>/task.md` | That stage, every requirement |
| What a stage must not do | `framework/stages/<stage>/constraints.md` | That stage, every requirement |
| The tables, columns, or save paths | `framework/stages/<stage>/output.md` | That stage, every requirement |
| What an audit checks | `framework/stages/<stage>/checklist.md` | That audit, every requirement |
| Stage-specific framing | `framework/stages/<stage>/context_stage.md` | That stage, every requirement |
| Which modules fill which slot | `framework/stages/<stage>/stage.json` | That stage, every requirement |
| Section order across all stages | `framework/skeletons/*.md` | **Every stage of that kind, every requirement** |
| Rules that apply everywhere | `framework/shared/*.md` | **Everything** |
| Stage order, or adding/removing a stage | `pipeline.json` | Everything |
| Defaults for future requirements | `requirements/_TEMPLATE/*` | New requirements only — existing ones are already copied |

A change in `framework/shared/` or in a skeleton propagates to every requirement
and every stage at the next build. That is the leverage — and the reason those
files are worth being careful with. **Nothing propagates retroactively:** prompts
already in `build/` keep their old text until you rebuild, and artifacts already
produced are untouched.

### The hard rules — things that break the pipeline's guarantees

These are not style preferences. Each one exists because breaking it destroys
something the pipeline is built to give you.

**Do not improve `source.md`.** Not the grammar, not the abbreviations, not the
missing detail. Every audit checks generated content back against these exact
words. An improvement you make here is an improvement no one can trace, and no
audit can distinguish it from a fact the business actually stated.

**Do not put requirements in `context.md`.** Anything stated only there is
treated as unsourced by design. If it is a requirement, it belongs in the source
document — go get it written down.

**Do not let an audit fix things.** An audit that corrects the artifact hides the
fact that the process produced a wrong one. Findings name a row ID, quote the
text, and state the required correction; someone else applies it. If you edit
`checklist.md` or `constraints_audit.md`, keep this property.

**Do not soften the verdict rule.** `FAIL` on any critical, `PASS_WITH_FINDINGS`
on any major, `PASS` otherwise, `BLOCKED` if the artifact never arrived. The rule
being mechanical is what stops an artifact being talked into passing.

**Do not blur the stages.** Scenarios describe intent; test cases describe
execution. Each audit checks for altitude drift in both directions, because that
is the failure that quietly destroys traceability.

**Keep every unresolved item visible.** Gap tables, blocked scenarios, deliberate
exclusions, the placeholder register — every stage has somewhere to put what the
source does not say. The pipeline never forces a choice between filling a hole
and leaving one silently. A stated gap is a correct result; an invented value is
a defect.

**Keep maintainer notes in HTML comments.** `run.py` strips `<!-- ... -->` from
every module at build time, so guidance for whoever edits the file never reaches
the model. If you add a note as plain prose instead, the model reads it as an
instruction.

---

## 11. How the builder assembles a prompt (internals)

You do not need this to use the tool. You need it to modify the tool's behaviour
confidently, and to understand error messages.

### The build sequence

```
  1. Read pipeline.json           → the ordered list of stage folder names
  2. Read each stage.json         → skeleton name, slots, gating
  3. Read requirements/<slug>/subject.json  → seq, title
  4. Warn on any requirement .md still containing "TEMPLATE:UNFILLED"
  5. For each target stage:
       a. Warn if gated_on and the gate's verdict.json is missing or FAIL
       b. Read the skeleton, strip HTML comments
       c. For each slot, resolve its module list → one concatenated string
       d. Add the built-in tokens (PROMPT_ID, BUILD_DATE, …)
       e. Verify every {{TOKEN}} in the skeleton has a value  → hard error if not
       f. Note any slot defined but unused
       g. Substitute tokens, twice
       h. Write build/<slug>/<dirname>.prompt.md
       i. mkdir artifacts/<slug>/<key>/
```

### Comment stripping

Every skeleton and module documents itself in an HTML comment block. `run.py`
removes all `<!-- ... -->` blocks (non-greedy, across newlines) before assembly,
then collapses runs of three or more blank lines. Two consequences worth knowing:

- Maintainer guidance never reaches the model — write as much of it as you like.
- Example token syntax inside a comment cannot be mistaken for a real slot.
- **Comments are also stripped from inlined artifacts.** If your saved `.md`
  artifact contains HTML comments, the audit will not see them.

### Slot resolution — the four prefixes

Every entry in a `slots` list is resolved by prefix:

| Entry | Resolves to |
|---|---|
| `@shared/x.md` | `framework/shared/x.md` |
| `@subject/x.md` | `requirements/<slug>/x.md` |
| `@artifact/<key>` | everything saved in `artifacts/<slug>/<key>/` |
| `x.md` | a file in this stage's own folder |
| any of the above + `?` | optional — silently skipped when the file is absent |

Lists concatenate in order, separated by a blank line. That is how a stage layers
generic constraints, then stage constraints, then the requirement's own
do-not-invent list into one section:

```json
"CONSTRAINTS": [
  "@shared/constraints_grounding.md",
  "@shared/conventions_ids.md",
  "constraints.md",
  "@subject/constraints_specific.md?"
]
```

Order in the list is order in the prompt. A missing non-optional file is a hard
error naming both the entry and the `stage.json` to fix.

### How `@artifact/` inlining works

For `@artifact/<key>`, `run.py` looks at `artifacts/<slug>/<key>/` and:

- **Folder missing or empty** → emits a blockquote reading "**NOT YET ATTACHED —
  &lt;Stage&gt; output.**", naming the folder, telling the model to attach the
  deliverable or save it and rebuild, and explicitly forbidding auditing from
  memory or reconstructing the artifact.
- **Text file** (`.md`, `.txt`, `.csv`, `.json`, `.yaml`, `.yml`) → inlined
  whole, inside a fenced code block, under a heading naming its path. `.json`
  files get a `json` fence.
- **Any other file** (`.xlsx`, `.pdf`, images) → a note that the file cannot be
  inlined, with an instruction to attach it and read every sheet before
  answering, and to stop and say so if it is not attached.

Files are processed in sorted order, and dotfiles are skipped. Because
`verdict.json` is a text file, it is inlined too — which is exactly how a
downstream generation stage gets to read the upstream audit's verdict and blocked
row IDs.

### The built-in tokens

Available in every skeleton and in every module, on top of the slot names:

| Token | Value |
|---|---|
| `{{PROMPT_ID}}` | `<stage code>-<subject seq>`, e.g. `RA-01` |
| `{{STAGE_TITLE}}` | The stage's `title` |
| `{{STAGE_CODE}}` | The stage's `code`, e.g. `RA` |
| `{{SUBJECT_TITLE}}` | The requirement's `title` |
| `{{SUBJECT_SLUG}}` | The requirement's folder name |
| `{{ARTIFACT_DIR}}` | `artifacts/<slug>/<stage key>` |
| `{{BUILD_DATE}}` | Today's date, ISO format, at build time |

Substitution runs **twice**, because module text may itself contain tokens — that
is how `output.md` can write a save path like
`{{ARTIFACT_DIR}}/{{PROMPT_ID}}_Test_Cases.xlsx` and have it come out fully
resolved.

Token names must be uppercase letters, digits, and underscores.

### Build-time validation

| Check | Result |
|---|---|
| Skeleton token with no slot behind it | **Hard error**, naming the missing slots and the `stage.json` to add them to |
| Non-optional module file missing | **Hard error**, naming the entry, the resolved path, and how to mark it optional |
| Slot defined but never used by the skeleton | A `note:` on stderr; the build continues |
| Requirement file still contains `TEMPLATE:UNFILLED` | A `warning:` on stderr; the build continues |
| Gated stage with missing or `FAIL` upstream verdict | A `warning:` on stderr; the build continues |

The first two exist so a half-wired stage cannot quietly produce a prompt with a
hole in it.

---

## 12. `stage.json` reference

```json
{
  "key": "test_scenarios",
  "code": "TS",
  "title": "Test Scenario Derivation",
  "skeleton": "generation.md",
  "gated_on": "requirement_audit",
  "produces": "Test scenario workbook and coverage matrix",
  "slots": {
    "ROLE":          ["@shared/role_qa_lead.md"],
    "CONTEXT":       ["@subject/context.md", "context_stage.md"],
    "SOURCE":        ["@subject/source.md"],
    "UPSTREAM":      ["@artifact/requirement_analysis", "@artifact/requirement_audit"],
    "TASK":          ["task.md"],
    "CONSTRAINTS":   ["@shared/constraints_grounding.md", "@shared/conventions_ids.md", "constraints.md", "@subject/constraints_specific.md?"],
    "OUTPUT_FORMAT": ["output.md"]
  }
}
```

| Field | Required | Meaning |
|---|---|---|
| `key` | yes | Stable identifier. **Also the artifact folder name** (`artifacts/<slug>/<key>/`) and how other stages reference it via `@artifact/<key>` and `gated_on`. |
| `code` | yes | Short code used in prompt IDs (`TS` → `TS-01`). Also accepted, case-insensitively, as a `build` argument. |
| `title` | yes | Human-readable title in the prompt header. |
| `skeleton` | yes | Filename under `framework/skeletons/`. |
| `gated_on` | no | Another stage's `key`. Its `verdict.json` is checked at build time and warned about. |
| `produces` | no | Documentation only. Not used by `run.py`. |
| `audits` | no | Documentation only. Records which stage this one reviews. |
| `slots` | yes | Map of skeleton token name → ordered list of module entries. |

### The slots each skeleton requires

**`generation.md`** — `ROLE`, `CONTEXT`, `SOURCE`, `UPSTREAM`, `TASK`,
`CONSTRAINTS`, `OUTPUT_FORMAT`

Section order: 1 Role · 2 Context · 3 Authoritative Source · 4 Upstream Input ·
5 Task · 6 Constraints · 7 Output Format · 8 Before You Answer

**`audit.md`** — `ROLE`, `CONTEXT`, `SOURCE`, `ARTIFACT_UNDER_AUDIT`, `TASK`,
`CHECKLIST`, `CONSTRAINTS`, `OUTPUT_FORMAT`

Section order: 1 Role · 2 Context · 3 Authoritative Source · 4 Artifact Under
Audit · 5 Task · 6 Audit Checklist · 7 Constraints · 8 Output Format · 9 Before
You Answer

Section 8 (generation) and section 9 (audit) are the closing self-checks, written
into the skeleton itself and identical for every stage of that kind.

---

## 13. Extending the pipeline

### Adding a stage

1. Create `framework/stages/07_whatever/`.
2. Write a `stage.json` with a unique `key` and `code`, naming a skeleton and
   filling every slot that skeleton requires.
3. Add the module files the slots reference (`task.md`, `output.md`, and either
   `constraints.md` or `checklist.md`).
4. Add `"07_whatever"` to the `stages` array in `pipeline.json`, in the position
   you want it to run.
5. `python3 run.py list` to confirm, then build.

`run.py` reads stages as data and needs no changes. If you forget a slot, the
build fails with the exact token and file to fix.

### Adding a shared module

Drop a `.md` file into `framework/shared/`, then reference it as
`@shared/yourfile.md` from any slot list in any `stage.json`. Remember the
concatenation order is the order you list it in.

### Adding a per-requirement file

Add the file to `requirements/_TEMPLATE/` so new requirements get it, then
reference it as `@subject/yourfile.md` in the stages that need it. **Mark it
optional with a trailing `?`** unless you are prepared to add it to every
existing requirement folder too — otherwise every older requirement stops
building.

### Adding a new skeleton

Write it into `framework/skeletons/`, using `{{UPPERCASE}}` tokens for its slots.
Any stage naming it must define every token it uses. The seven built-in tokens
are always available and never need declaring.

### Removing or reordering stages

Edit the `stages` array in `pipeline.json`. Removing a stage that another stage
references via `@artifact/` or `gated_on` will not error at load time, but the
referencing stage will find an empty artifact folder and emit the "NOT YET
ATTACHED" block — so clean up those references too.

---

## 14. Troubleshooting — every message the tool can print

### Errors (exit code 1, nothing is written)

| Message | Cause | Fix |
|---|---|---|
| `Unknown stage 'x'. Known stages: …` | Typo, or the stage is not in `pipeline.json`. | Use a key, directory name, or code from `run.py list`. |
| `No requirement folder 'x'. Available: …` | Slug typo, or the folder was never created. | `run.py new x`, or use a listed slug. |
| `Missing requirements/x/subject.json` | The folder exists but is not a valid requirement. | Copy `subject.json` from `_TEMPLATE/` and fill in `seq`, `slug`, `title`. |
| `pipeline.json lists 'x' but …/stage.json does not exist` | `pipeline.json` names a folder that has no `stage.json`. | Create the `stage.json`, or remove the entry. |
| `Stage 'x' names skeleton y.md, which does not exist` | `skeleton` field typo. | Match a filename in `framework/skeletons/`. |
| `Stage 'x' references 'y' but <path> does not exist.` | A slot lists a module that is not there. | Create the file, or append `?` to the entry to make it optional. |
| `Skeleton y.md needs slots [...] which stage 'x' does not define.` | The skeleton has a token with no slot behind it. | Add those keys to `slots` in that stage's `stage.json`. |
| `requirements/x already exists` | `run.py new` on an existing slug. | Pick another slug, or delete the folder first if you really mean to start over. |
| `--from <file> does not exist` | Bad path on `run.py new`. | Check the path. |
| `build needs a stage name, or --all` | `run.py build <slug>` with no stage. | Add a stage name or `--all`. |

### Warnings (build still succeeds)

| Message | Meaning | What to do |
|---|---|---|
| `warning: requirements/x/context.md is still the unedited template.` | The file still contains `TEMPLATE:UNFILLED`. | Fill it in and delete the comment block. The prompt is being built from boilerplate until you do. |
| `warning: <stage> normally follows a signed-off '<gate>'; no verdict.json found there yet.` | The upstream audit has not been run, or its verdict was never saved. | Run the audit and save `verdict.json`, then rebuild. Harmless if you are only previewing. |
| `warning: upstream audit '<gate>' recorded verdict FAIL.` | An independent audit rejected the artifact this stage builds on. | Fix the upstream artifact, re-audit, save the new verdict, rebuild. |
| `note: stage 'x' defines unused slots [...]` | `stage.json` defines a slot the skeleton never uses. | Remove the slot, or add the token to the skeleton. Harmless either way. |

### Symptoms without a message

| Symptom | Cause | Fix |
|---|---|---|
| An audit prompt's section 4 says "NOT YET ATTACHED" | You built the audit before saving the upstream artifact, or saved it into the wrong folder. | Save into `artifacts/<slug>/<upstream key>/` — the **key**, not the numbered directory name — then rebuild. |
| The audit says it cannot read the artifact and returns `BLOCKED` | Only the `.xlsx` was saved, and you did not attach it. | Save the `.md` mirror as well, then rebuild. That is what makes the artifact travel inside the prompt. |
| The model produces test cases at the scenario stage | You pasted the wrong prompt, or the conversation carried context from an earlier stage. | Fresh conversation, correct prompt file. |
| A prompt shows `<feature>` and `<system>` placeholders in section 2 | `context.md` was never filled in. | Fill it in and rebuild — you should also have seen the template warning. |
| `status` shows `UNREADABLE` in the verdict column | `verdict.json` exists but is not valid JSON. | Open it and fix the syntax — most often a stray Markdown code fence copied along with the JSON. |
| Your edit to a built prompt vanished | `build/` is regenerated on every build. | Make the change in the module under `framework/`, then rebuild. |
| Every requirement suddenly builds differently | Something in `framework/shared/` or a skeleton changed. | Intended leverage — but check the diff before you keep it. |

---

## 15. Gotchas worth knowing before they bite

- **The artifact folder is named by the stage `key`, not the numbered directory.**
  It is `artifacts/<slug>/requirement_analysis/`, not
  `artifacts/<slug>/01_requirement_analysis/`. `run.py build` creates the right
  folder for you — save into the one that is already there.

- **`build --all` on a fresh requirement is a preview, not a plan.** Stages 02–06
  will contain "NOT YET ATTACHED" placeholders. Rebuild each stage when you are
  actually ready to run it.

- **Gating warns; it does not block.** Nothing stops you pasting a stage built on
  a `FAIL`. The discipline is yours to keep.

- **HTML comments are stripped from artifacts too.** If you annotate a saved
  `.md` artifact with `<!-- ... -->`, the audit will never see the annotation.

- **`verdict.json` gets inlined into downstream prompts.** That is intended — it
  is how a generation stage learns which upstream rows are blocked — but it does
  mean anything you write in that file is read by the model.

- **Rebuild after every framework edit.** Prompts in `build/` are snapshots. They
  do not update themselves.

- **`seq` is baked into every prompt ID.** Changing it mid-flight desynchronises
  the IDs already written into your artifacts. Set it once.

- **Slug characters matter.** The slug becomes a folder name in three places.
  Lowercase, underscores, no spaces.

- **A fresh conversation per stage.** Every prompt is self-contained and carries
  its own upstream input. Reusing a conversation reintroduces exactly the
  cross-contamination the pipeline exists to prevent.

- **`--from` only seeds `source.md`.** It does not fill in `context.md` or
  `constraints_specific.md`, which is why you will still see template warnings
  after a `new --from`.

---

## 16. FAQ

**Does this call an AI model?**
No. `run.py` assembles text files. You do the pasting. There is no API key, no
network access, and no dependency to install.

**Can I automate the paste step?**
Nothing stops you feeding `build/<slug>/<stage>.prompt.md` to an API and writing
the response into the artifact folder. The pipeline is deliberately agnostic
about how the prompt gets run — it only cares that the artifact lands in the
right folder in a readable format.

**Do I have to run all six stages?**
No, but each stage's value depends on the one before it. Skipping an audit means
the next stage builds on unreviewed work — which is the specific failure the
design exists to prevent.

**What if the requirement changes mid-flight?**
Update `source.md` and re-run from stage 01. Everything downstream traces to the
source, so a source change invalidates the chain. Your old artifacts stay on
disk; move or delete them so the rebuild does not inline stale content.

**Can two people work on different requirements at once?**
Yes. Requirements are fully isolated — separate folders under `requirements/`,
`build/`, and `artifacts/`. They only collide if both edit `framework/`.

**Can I run several requirements through the same framework?**
That is the design. `run.py list` shows them all, and each gets its own `seq`
and therefore its own prompt IDs.

**Why does the audit have to re-derive the coverage matrix instead of checking
the one it was given?**
Because a coverage matrix that overstates coverage is invisible to a check that
trusts it. Stages 04 and 06 both explicitly rebuild the chain independently and
report mismatches; an overstated `COMPLETE` is a critical finding.

**What if the source really is vague?**
Then the correct deliverable records the vagueness — as an ambiguity, a gap, a
blocked scenario, or a placeholder — rather than resolving it. An artifact that
faithfully reflects a vague source is *passing*. Vagueness in the source is a
finding against the source, never a licence to mark the artifact wrong.

**Can I delete `build/`?**
Yes, any time. It regenerates. Never delete `artifacts/` — that is the work
product, and it is also the input to every audit.

**Where do I change the output tables?**
`framework/stages/<stage>/output.md`. Remember it applies to every requirement.

**Why is `constraints_specific.md` optional?**
So the pipeline runs on day one without you having to enumerate the domain's
traps first. It is optional, not unimportant — filling it in is what makes the
audits sharp, because it names the specific traps rather than relying on the
generic rule.

---

## 17. Glossary

| Term | Meaning |
|---|---|
| **Artifact** | A deliverable produced by a stage and saved under `artifacts/<slug>/<key>/`. The real work product, and the input to the next stage. |
| **Audit stage** | A stage that reviews an artifact against the source and a checklist, records findings and a verdict, and never fixes anything. |
| **Blocked** | An item that cannot proceed until a named `GAP-nn` is closed. Also a verdict meaning the artifact never arrived. |
| **Gate / `gated_on`** | A declaration that a stage normally follows a signed-off audit. Checked at build time; produces a warning, not a block. |
| **Generation stage** | A stage that produces a deliverable. |
| **Module** | One small Markdown file under `framework/` that fills part of a slot. |
| **Placeholder** | A value the source does not supply, written `<PLACEHOLDER: description>` so it can never be mistaken for an agreed requirement. |
| **Prompt ID** | `<code>-<seq>`, e.g. `RA-01`. Unique per stage per requirement. |
| **`seq`** | The two-digit number identifying a requirement. Assigned automatically; becomes the numeric half of every prompt ID. |
| **Skeleton** | A template defining the section order of a prompt, with `{{TOKEN}}` slots. |
| **Slot** | A named hole in a skeleton, filled by an ordered list of modules declared in `stage.json`. |
| **Slug** | The folder name for a requirement, used identically under `requirements/`, `build/`, and `artifacts/`. |
| **Source** | The verbatim requirement text in `source.md`. The only ground truth in the entire pipeline. |
| **Stage key** | The stable identifier for a stage, and the name of its artifact folder. |
| **Verdict** | `PASS`, `PASS_WITH_FINDINGS`, `FAIL`, or `BLOCKED`, derived mechanically from finding severities. |

---

## Appendix — one-page cheat sheet

```bash
# See everything
python3 run.py list

# Start a requirement
python3 run.py new <slug> --from ./raw_requirement.md --title "Human Name"

# Fill in, then delete the TEMPLATE:UNFILLED comment from each:
#   requirements/<slug>/source.md                 (verbatim, do not improve)
#   requirements/<slug>/context.md                (framing only, no requirements)
#   requirements/<slug>/constraints_specific.md   (this domain's traps)

# For each stage in order: build → paste → save → next
python3 run.py build <slug> requirement_analysis   # → save .xlsx + .md
python3 run.py build <slug> requirement_audit      # → save .xlsx + .md + verdict.json
python3 run.py build <slug> test_scenarios         # → save .xlsx + .md
python3 run.py build <slug> scenario_audit         # → save .xlsx + .md + verdict.json
python3 run.py build <slug> test_cases             # → save .xlsx + .md
python3 run.py build <slug> testcase_audit         # → save .xlsx + .md + verdict.json

# Where am I?
python3 run.py status <slug>
```

**Save into `artifacts/<slug>/<stage_key>/`. Both formats. Always.**

**On `FAIL`: fix the artifact, re-audit, save the new verdict, then continue.**
