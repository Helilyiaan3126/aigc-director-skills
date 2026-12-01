#!/usr/bin/env python3
"""Cross-platform zero-dependency installer for aigc-director-skills.

Copies selected (or all) skills defined in skills-manifest.json into a target
directory or standard agent skill location (Claude Code, Codex, Antigravity,
or project-local .agents/skills).
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "skills-manifest.json"

AGENT_TARGET_PRESETS: dict[str, Path] = {
    "claude-code": Path.home() / ".claude" / "skills",
    "claude": Path.home() / ".claude" / "skills",
    "codex": Path.home() / ".codex" / "skills",
    "antigravity": Path.home() / ".gemini" / "skills",
    "gemini": Path.home() / ".gemini" / "skills",
    "t3-code": Path(".agents") / "skills",
    "project": Path(".agents") / "skills",
}

IGNORED_NAMES = {
    ".DS_Store",
    "Thumbs.db",
    "__pycache__",
}


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


def load_manifest(manifest_path: Path = MANIFEST_PATH) -> dict[str, Any]:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def resolve_target_dir(agent: str | None, target: Path | None) -> Path:
    if target is not None:
        return target.expanduser().resolve()
    if agent is not None:
        return AGENT_TARGET_PRESETS[agent].expanduser().resolve()
    return (Path.cwd() / ".agents" / "skills").resolve()


def iter_skill_files(skill_dir: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(skill_dir).parts
        if any(part in IGNORED_NAMES or part.startswith(".") for part in rel_parts):
            continue
        files.append(path)
    return files


def select_skills(
    manifest: dict[str, Any], requested: list[str] | None
) -> list[dict[str, Any]]:
    skills_by_name = {item["name"]: item for item in manifest.get("skills", [])}
    if not requested:
        return list(manifest.get("skills", []))
    unknown = [name for name in requested if name not in skills_by_name]
    if unknown:
        valid = ", ".join(sorted(skills_by_name))
        raise ValueError(
            f"Unknown skill(s): {', '.join(unknown)}. Valid skills: {valid}"
        )
    seen: set[str] = set()
    selected: list[dict[str, Any]] = []
    for name in requested:
        if name not in seen:
            seen.add(name)
            selected.append(skills_by_name[name])
    return selected


def install_skills(
    repo_root: Path,
    selected: list[dict[str, Any]],
    target_dir: Path,
    dry_run: bool = False,
    force: bool = False,
) -> int:
    conflicts: list[Path] = []
    plans: list[tuple[str, Path, Path, list[Path]]] = []

    for entry in selected:
        name = entry["name"]
        src_dir = (repo_root / entry["path"]).resolve()
        if not src_dir.is_dir():
            print(f"[install_skills] ERROR: source skill directory missing: {src_dir}", file=sys.stderr)
            return 2
        files = iter_skill_files(src_dir)
        dest_dir = target_dir / entry.get("install_subdir", name)
        if dest_dir.exists() and not force:
            conflicts.append(dest_dir)
        plans.append((name, src_dir, dest_dir, files))

    mode_label = "DRY-RUN" if dry_run else "INSTALL"
    print(f"[install_skills] Mode: {mode_label}")
    print(f"[install_skills] Target: {target_dir}")
    print(f"[install_skills] Selected skills ({len(plans)}):")

    if conflicts and not dry_run:
        for path in conflicts:
            print(
                f"[install_skills] ERROR: destination already exists: {path} (re-run with --force to overwrite)",
                file=sys.stderr,
            )
        return 2

    total_files = 0
    for name, src_dir, dest_dir, files in plans:
        status = "WOULD OVERWRITE" if dest_dir.exists() and force else (
            "EXISTS (pass --force)" if dest_dir.exists() else "NEW"
        )
        print(f"  - {name} -> {dest_dir} [{status}, {len(files)} file(s)]")
        for src_file in files:
            rel = src_file.relative_to(src_dir)
            print(f"      * {rel.as_posix()}")
            total_files += 1

        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)
            if dest_dir.exists():
                shutil.rmtree(dest_dir)
            dest_dir.mkdir(parents=True, exist_ok=True)
            for src_file in files:
                rel = src_file.relative_to(src_dir)
                out_file = dest_dir / rel
                out_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, out_file)

    if dry_run:
        print(
            f"[install_skills] Dry-run complete: {len(plans)} skill(s), {total_files} file(s) planned. No files written."
        )
    else:
        print(
            f"[install_skills] Installed {len(plans)} skill(s) ({total_files} file(s)) to {target_dir}."
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Install aigc-director-skills into an AI coding agent skills directory."
    )
    parser.add_argument(
        "--agent",
        choices=sorted(AGENT_TARGET_PRESETS),
        help="Preset target agent directory (claude-code, codex, antigravity, t3-code/project).",
    )
    parser.add_argument(
        "--target",
        type=Path,
        help="Explicit destination directory (overrides --agent; defaults to ./.agents/skills).",
    )
    parser.add_argument(
        "--skills",
        nargs="+",
        metavar="SKILL",
        help="Subset of skill names to install (default: all skills in skills-manifest.json).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show planned installations without creating or modifying files.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing skill directories in the target location.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all skills registered in skills-manifest.json and exit.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON when used with --list.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    manifest = load_manifest()

    if args.list:
        skills = manifest.get("skills", [])
        if args.json:
            print(json.dumps(skills, ensure_ascii=False, indent=2))
        else:
            for item in skills:
                print(f"{item['name']}  [{item['category']}]  - {item['summary']}")
        return 0

    try:
        selected = select_skills(manifest, args.skills)
    except ValueError as exc:
        print(f"[install_skills] ERROR: {exc}", file=sys.stderr)
        return 2

    target_dir = resolve_target_dir(args.agent, args.target)
    return install_skills(
        repo_root=REPO_ROOT,
        selected=selected,
        target_dir=target_dir,
        dry_run=args.dry_run,
        force=args.force,
    )


if __name__ == "__main__":
    raise SystemExit(main())
