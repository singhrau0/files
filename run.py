#!/usr/bin/env python3
"""
Prompt pipeline builder.

Three layers, and only one of them ever changes per requirement:

  framework/skeletons/  the SHAPE of a prompt (slot tokens, section order)
  framework/stages/     what FILLS the slots for each stage (task, constraints,
                        checklist, output format) - fixed across requirements
  requirements/<slug>/  the ONLY per-requirement content (source, context,
                        subject-specific do-not-invent list)

A stage is data, not code. framework/stages/<n>_<key>/stage.json names a
skeleton and maps every token in that skeleton to one or more module files.
Adding a stage means adding a folder; this script does not change.

Commands
    python run.py list
    python run.py new checkout --from ./dropped_requirement.md
    python run.py build checkout requirement_analysis
    python run.py build checkout --all
    python run.py status checkout

Slot entries in stage.json are resolved by prefix:
    @shared/x.md       framework/shared/x.md
    @subject/x.md      requirements/<slug>/x.md
    @artifact/<key>    the artifacts produced by stage <key> (inlined if text,
                       referenced as an attachment if binary)
    x.md               a file in this stage's own folder
    ...?               a trailing '?' marks the entry optional - silently
                       skipped when the file is absent
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FRAMEWORK = ROOT / "framework"
SKELETONS = FRAMEWORK / "skeletons"
SHARED = FRAMEWORK / "shared"
STAGES = FRAMEWORK / "stages"
SUBJECTS = ROOT / "requirements"
BUILD = ROOT / "build"
ARTIFACTS = ROOT / "artifacts"
PIPELINE = ROOT / "pipeline.json"
TEMPLATE_SUBJECT = SUBJECTS / "_TEMPLATE"

TOKEN_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
BLANKS_RE = re.compile(r"\n{3,}")
TEXT_EXT = {".md", ".txt", ".csv", ".json", ".yaml", ".yml"}


class BuildError(Exception):
    pass


def read_module(path: Path) -> str:
    """Read a skeleton or module, dropping its maintainer comments.

    Every file here documents itself in an HTML comment block. Those notes are
    for whoever edits the file, not for the model, so they are stripped before
    assembly - which also keeps example token syntax inside a comment from being
    mistaken for a real slot.
    """
    text = COMMENT_RE.sub("", path.read_text())
    return BLANKS_RE.sub("\n\n", text).strip()


# --------------------------------------------------------------------------
# loading
# --------------------------------------------------------------------------

def load_pipeline() -> list[dict]:
    """Return the ordered stage list, each entry merged with its stage.json."""
    if not PIPELINE.exists():
        raise BuildError(f"Missing {PIPELINE}")
    order = json.loads(PIPELINE.read_text())["stages"]
    stages = []
    for dirname in order:
        cfg_path = STAGES / dirname / "stage.json"
        if not cfg_path.exists():
            raise BuildError(f"pipeline.json lists '{dirname}' but {cfg_path} does not exist")
        cfg = json.loads(cfg_path.read_text())
        cfg["dir"] = STAGES / dirname
        cfg["dirname"] = dirname
        stages.append(cfg)
    return stages


def find_stage(stages: list[dict], key: str) -> dict:
    for s in stages:
        if s["key"] == key or s["dirname"] == key or s["code"].lower() == key.lower():
            return s
    known = ", ".join(s["key"] for s in stages)
    raise BuildError(f"Unknown stage '{key}'. Known stages: {known}")


def load_subject(slug: str) -> dict:
    path = SUBJECTS / slug
    if not path.is_dir():
        available = sorted(p.name for p in SUBJECTS.iterdir()
                           if p.is_dir() and not p.name.startswith("_"))
        raise BuildError(f"No requirement folder '{slug}'. Available: {', '.join(available) or '(none)'}")
    cfg_path = path / "subject.json"
    if not cfg_path.exists():
        raise BuildError(f"Missing {cfg_path}")
    cfg = json.loads(cfg_path.read_text())
    cfg["slug"] = slug
    cfg["dir"] = path
    return cfg


# --------------------------------------------------------------------------
# slot resolution
# --------------------------------------------------------------------------

def resolve_path(entry: str, stage: dict, subject: dict) -> tuple[Path | None, bool, str]:
    """Map a slot entry to (path, optional, kind)."""
    optional = entry.endswith("?")
    entry = entry[:-1] if optional else entry

    if entry.startswith("@shared/"):
        return SHARED / entry[len("@shared/"):], optional, "file"
    if entry.startswith("@subject/"):
        return subject["dir"] / entry[len("@subject/"):], optional, "file"
    if entry.startswith("@artifact/"):
        return ARTIFACTS / subject["slug"] / entry[len("@artifact/"):], optional, "artifact"
    return stage["dir"] / entry, optional, "file"


def render_artifact_dir(path: Path, stage_key: str) -> str:
    """Inline every text artifact in a directory; reference binaries by path."""
    label = stage_key.replace("_", " ").title()
    if not path.is_dir() or not any(path.iterdir()):
        return (
            f"> **NOT YET ATTACHED — {label} output.**\n"
            f"> The artifact this audit reviews has not been saved to `{path.relative_to(ROOT)}/`.\n"
            f"> Attach the {label} deliverable to this conversation before answering, or\n"
            f"> save it into that folder and rebuild this prompt with `run.py build`.\n"
            f"> Do not audit from memory and do not reconstruct the artifact yourself."
        )

    blocks = []
    for f in sorted(path.iterdir()):
        if f.name.startswith("."):
            continue
        rel = f.relative_to(ROOT)
        if f.suffix.lower() in TEXT_EXT:
            fence = "json" if f.suffix.lower() == ".json" else ""
            blocks.append(f"### {label} artifact — `{rel}`\n\n```{fence}\n{read_module(f)}\n```")
        else:
            blocks.append(
                f"### {label} artifact — `{rel}` (binary)\n\n"
                f"This file cannot be inlined. Attach `{f.name}` to the conversation and read every\n"
                f"sheet in it before answering. If it is not attached, stop and say so."
            )
    return "\n\n".join(blocks)


def resolve_group(entries, stage: dict, subject: dict) -> str:
    parts = []
    for entry in entries:
        path, optional, kind = resolve_path(entry, stage, subject)
        if kind == "artifact":
            parts.append(render_artifact_dir(path, path.name))
            continue
        if not path.exists():
            if optional:
                continue
            raise BuildError(
                f"Stage '{stage['key']}' references '{entry}' but {path} does not exist.\n"
                f"Create it, or mark the entry optional by appending '?' in {stage['dir']/'stage.json'}."
            )
        parts.append(read_module(path))
    return "\n\n".join(p for p in parts if p)


# --------------------------------------------------------------------------
# build
# --------------------------------------------------------------------------

def build_stage(stage: dict, subject: dict) -> tuple[str, Path]:
    skeleton_path = SKELETONS / stage["skeleton"]
    if not skeleton_path.exists():
        raise BuildError(f"Stage '{stage['key']}' names skeleton {stage['skeleton']}, which does not exist")
    skeleton = read_module(skeleton_path)

    prompt_id = f"{stage['code']}-{subject['seq']}"
    artifact_dir = f"artifacts/{subject['slug']}/{stage['key']}"

    values = {
        "PROMPT_ID": prompt_id,
        "STAGE_TITLE": stage["title"],
        "STAGE_CODE": stage["code"],
        "SUBJECT_TITLE": subject["title"],
        "SUBJECT_SLUG": subject["slug"],
        "ARTIFACT_DIR": artifact_dir,
        "BUILD_DATE": date.today().isoformat(),
    }
    for slot, entries in stage.get("slots", {}).items():
        values[slot] = resolve_group(entries, stage, subject)

    needed = set(TOKEN_RE.findall(skeleton))
    missing = needed - set(values)
    if missing:
        raise BuildError(
            f"Skeleton {stage['skeleton']} needs slots {sorted(missing)} which stage "
            f"'{stage['key']}' does not define. Add them to slots in {stage['dir']/'stage.json'}."
        )
    unused = set(stage.get("slots", {})) - needed
    if unused:
        print(f"  note: stage '{stage['key']}' defines unused slots {sorted(unused)}", file=sys.stderr)

    # Two passes: module text may itself contain tokens (e.g. {{ARTIFACT_DIR}}).
    out = skeleton
    for _ in range(2):
        out = TOKEN_RE.sub(lambda m: str(values.get(m.group(1), m.group(0))), out)

    dest = BUILD / subject["slug"] / f"{stage['dirname']}.prompt.md"
    return out, dest


def read_verdict(subject_slug: str, stage_key: str) -> str | None:
    vpath = ARTIFACTS / subject_slug / stage_key / "verdict.json"
    if not vpath.exists():
        return None
    try:
        return json.loads(vpath.read_text()).get("verdict")
    except (json.JSONDecodeError, AttributeError):
        return "UNREADABLE"


def cmd_build(args) -> int:
    stages = load_pipeline()
    subject = load_subject(args.subject)
    targets = stages if args.all else [find_stage(stages, args.stage)]

    for f in sorted(subject["dir"].glob("*.md")):
        if "TEMPLATE:UNFILLED" in f.read_text():
            print(f"  warning: {f.relative_to(ROOT)} is still the unedited template. "
                  f"The prompt will be built from boilerplate.", file=sys.stderr)

    for stage in targets:
        gate = stage.get("gated_on")
        if gate:
            verdict = read_verdict(subject["slug"], gate)
            if verdict is None:
                print(f"  warning: {stage['key']} normally follows a signed-off '{gate}'; "
                      f"no verdict.json found there yet.", file=sys.stderr)
            elif verdict == "FAIL":
                print(f"  warning: upstream audit '{gate}' recorded verdict FAIL. "
                      f"Fix the upstream artifact before trusting this stage.", file=sys.stderr)

        text, dest = build_stage(stage, subject)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)
        (ARTIFACTS / subject["slug"] / stage["key"]).mkdir(parents=True, exist_ok=True)
        print(f"built  {dest.relative_to(ROOT)}")
    return 0


def cmd_list(args) -> int:
    stages = load_pipeline()
    print("Stages (pipeline order):\n")
    for s in stages:
        gate = f"  [needs {s['gated_on']} signed off]" if s.get("gated_on") else ""
        print(f"  {s['code']:<4} {s['key']:<22} {s['title']}{gate}")
    subs = sorted(p.name for p in SUBJECTS.iterdir()
                  if p.is_dir() and not p.name.startswith("_"))
    print("\nRequirements:\n")
    for s in subs:
        try:
            cfg = load_subject(s)
            print(f"  {cfg['seq']:<4} {s:<22} {cfg['title']}")
        except BuildError:
            print(f"       {s:<22} (invalid subject.json)")
    if not subs:
        print("  (none yet — run: python run.py new <slug>)")
    return 0


def cmd_status(args) -> int:
    stages = load_pipeline()
    subject = load_subject(args.subject)
    print(f"{subject['title']}  ({subject['slug']}, seq {subject['seq']})\n")
    print(f"  {'STAGE':<24} {'PROMPT':<8} {'ARTIFACT':<10} VERDICT")
    for s in stages:
        prompt = BUILD / subject["slug"] / f"{s['dirname']}.prompt.md"
        adir = ARTIFACTS / subject["slug"] / s["key"]
        produced = [f for f in adir.iterdir()
                    if adir.is_dir() and not f.name.startswith(".")] if adir.is_dir() else []
        verdict = read_verdict(subject["slug"], s["key"]) or "-"
        print(f"  {s['key']:<24} {'built' if prompt.exists() else '-':<8} "
              f"{(str(len(produced)) + ' file(s)') if produced else '-':<10} {verdict}")
    return 0


def cmd_new(args) -> int:
    slug = args.subject
    dest = SUBJECTS / slug
    if dest.exists():
        raise BuildError(f"{dest} already exists")
    if not TEMPLATE_SUBJECT.is_dir():
        raise BuildError(f"Missing template at {TEMPLATE_SUBJECT}")
    shutil.copytree(TEMPLATE_SUBJECT, dest)

    used = set()
    for p in SUBJECTS.iterdir():
        cfg = p / "subject.json"
        if p.is_dir() and not p.name.startswith("_") and cfg.exists():
            try:
                used.add(json.loads(cfg.read_text()).get("seq"))
            except json.JSONDecodeError:
                pass
    seq = next(f"{n:02d}" for n in range(1, 100) if f"{n:02d}" not in used)

    cfg = json.loads((dest / "subject.json").read_text())
    cfg["seq"] = seq
    cfg["slug"] = slug
    cfg["title"] = args.title or slug.replace("_", " ").replace("-", " ").title()
    (dest / "subject.json").write_text(json.dumps(cfg, indent=2) + "\n")

    if args.source:
        src = Path(args.source)
        if not src.exists():
            raise BuildError(f"--from {src} does not exist")
        (dest / "source.md").write_text(src.read_text())
        print(f"copied {src} -> {(dest/'source.md').relative_to(ROOT)}")

    print(f"created {dest.relative_to(ROOT)}  (seq {seq})")
    print("\nNext, fill in these three files — nothing else needs to change:")
    for f in ("source.md", "context.md", "constraints_specific.md"):
        print(f"  {(dest/f).relative_to(ROOT)}")
    print(f"\nThen: python run.py build {slug} --all")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="show stages and requirements").set_defaults(fn=cmd_list)

    p = sub.add_parser("new", help="scaffold a new requirement folder")
    p.add_argument("subject")
    p.add_argument("--from", dest="source", help="seed source.md from this file")
    p.add_argument("--title", help="human-readable name")
    p.set_defaults(fn=cmd_new)

    p = sub.add_parser("build", help="assemble stage prompt(s)")
    p.add_argument("subject")
    p.add_argument("stage", nargs="?", help="stage key, dir name, or code")
    p.add_argument("--all", action="store_true", help="build every stage")
    p.set_defaults(fn=cmd_build)

    p = sub.add_parser("status", help="show what has been built and signed off")
    p.add_argument("subject")
    p.set_defaults(fn=cmd_status)

    args = ap.parse_args()
    if args.cmd == "build" and not args.all and not args.stage:
        ap.error("build needs a stage name, or --all")
    try:
        return args.fn(args)
    except BuildError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
