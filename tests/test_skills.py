"""Standard-library unittest suite for aigc-director-skills."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
MANIFEST_PATH = REPO_ROOT / "skills-manifest.json"
INSTALLER_SCRIPT = REPO_ROOT / "scripts" / "install_skills.py"
HYGIENE_SCRIPT = REPO_ROOT / "scripts" / "check_hygiene.py"

EXPECTED_SKILLS = {
    "compile-audio-into-html-tutorial",
    "h3-2d-action-master",
    "moss-k2-art-director",
    "run-minimax-h3-profile-pipeline",
    "write-h3-storyboard-prompt",
}

FENCE_RX = re.compile(r"```[\s\S]*?```", re.MULTILINE)
INLINE_CODE_RX = re.compile(r"`[^`\r\n]+`")
MD_LINK_RX = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")

# Generic hygiene guardrails (built with hex escapes so this file stays clean).
FORBIDDEN_SKILL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("windows_drive_path", re.compile(r"(?i)[A-Za-z]:\x5c[^\s\"'`]+")),
    ("internal_feedback_footer", re.compile(r"skill-outcome-footer|report_skill_outcome")),
]


def parse_frontmatter(md_text: str) -> tuple[dict[str, str], str]:
    lines = md_text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter delimiter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")

    data: dict[str, str] = {}
    for raw_line in lines[1:end_idx]:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"Malformed frontmatter line: {raw_line!r}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        data[key] = value
    body = "\n".join(lines[end_idx + 1 :])
    return data, body


def run_python(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, *args],
        cwd=str(cwd or REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        check=False,
    )


class TestSkillRepository(unittest.TestCase):
    def test_manifest_matches_disk_skills_strictly(self) -> None:
        self.assertTrue(MANIFEST_PATH.is_file(), "skills-manifest.json must exist")
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

        for required_key in ("schema_version", "repository", "version", "license", "supported_agents", "skills"):
            self.assertIn(required_key, manifest)

        agent_ids = {item["id"] for item in manifest["supported_agents"]}
        self.assertEqual(agent_ids, {"claude-code", "codex", "antigravity", "t3-code"})

        disk_dirs = {p.name for p in SKILLS_DIR.iterdir() if p.is_dir()}
        manifest_names = {item["name"] for item in manifest["skills"]}

        self.assertEqual(disk_dirs, EXPECTED_SKILLS)
        self.assertEqual(manifest_names, EXPECTED_SKILLS)

        for entry in manifest["skills"]:
            skill_dir = REPO_ROOT / entry["path"]
            entry_file = REPO_ROOT / entry["entry"]
            self.assertTrue(skill_dir.is_dir(), f"Missing skill dir: {skill_dir}")
            self.assertTrue(entry_file.is_file(), f"Missing SKILL.md: {entry_file}")
            self.assertEqual(entry["install_subdir"], entry["name"])
            self.assertTrue(entry["triggers"], f"Triggers must be non-empty for {entry['name']}")
            self.assertTrue(entry["prerequisites"], f"Prerequisites must be non-empty for {entry['name']}")
            self.assertTrue(set(entry["supported_agents"]).issubset(agent_ids))

            # Ensure no hidden tracker artifacts exist inside any skill directory.
            for item in skill_dir.rglob("*"):
                self.assertFalse(
                    item.name.startswith("."),
                    f"Unexpected hidden file inside skill pack: {item.relative_to(REPO_ROOT)}",
                )

            # Ensure manifest references match actual files under references/ 1-to-1.
            declared_refs = {Path(r).as_posix() for r in entry.get("references", [])}
            for ref in declared_refs:
                self.assertTrue((REPO_ROOT / ref).is_file(), f"Declared reference missing: {ref}")
            ref_dir = skill_dir / "references"
            actual_refs = (
                {p.relative_to(REPO_ROOT).as_posix() for p in ref_dir.rglob("*.md") if p.is_file()}
                if ref_dir.is_dir()
                else set()
            )
            self.assertEqual(declared_refs, actual_refs, f"Reference mismatch for {entry['name']}")

    def test_every_skill_has_valid_yaml_frontmatter_and_clean_body(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for entry in manifest["skills"]:
            skill_md = REPO_ROOT / entry["entry"]
            text = skill_md.read_text(encoding="utf-8")
            frontmatter, body = parse_frontmatter(text)

            self.assertEqual(frontmatter.get("name"), entry["name"])
            description = frontmatter.get("description", "")
            self.assertIsInstance(description, str)
            self.assertGreaterEqual(len(description.strip()), 20)
            self.assertGreaterEqual(len(body.strip()), 200)

            for rule_name, pattern in FORBIDDEN_SKILL_PATTERNS:
                self.assertIsNone(
                    pattern.search(text),
                    f"{skill_md.relative_to(REPO_ROOT)} matched forbidden pattern {rule_name}",
                )
            for ref in entry.get("references", []):
                ref_path = REPO_ROOT / ref
                ref_text = ref_path.read_text(encoding="utf-8")
                for rule_name, pattern in FORBIDDEN_SKILL_PATTERNS:
                    self.assertIsNone(
                        pattern.search(ref_text),
                        f"{ref} matched forbidden pattern {rule_name}",
                    )

    def test_no_broken_relative_markdown_links(self) -> None:
        md_files = [
            p
            for p in REPO_ROOT.rglob("*.md")
            if ".git" not in p.parts and "__pycache__" not in p.parts
        ]
        self.assertGreaterEqual(len(md_files), 10)

        broken: list[str] = []
        for md_path in sorted(md_files):
            raw = md_path.read_text(encoding="utf-8")
            stripped = INLINE_CODE_RX.sub("", FENCE_RX.sub("", raw))
            for match in MD_LINK_RX.finditer(stripped):
                target = match.group(1).strip()
                if (
                    not target
                    or target.startswith("#")
                    or target.startswith("http://")
                    or target.startswith("https://")
                    or target.startswith("mailto:")
                ):
                    continue
                rel_part = target.split("#", 1)[0]
                if not rel_part:
                    continue
                resolved = (md_path.parent / rel_part).resolve()
                try:
                    resolved.relative_to(REPO_ROOT.resolve())
                except ValueError:
                    broken.append(f"{md_path.relative_to(REPO_ROOT)} -> {target} (escapes repo)")
                    continue
                if not resolved.exists():
                    broken.append(f"{md_path.relative_to(REPO_ROOT)} -> {target} (missing)")

        self.assertEqual(broken, [], "Broken relative Markdown links found:\n" + "\n".join(broken))

    def test_installer_list_and_dry_run(self) -> None:
        proc_list = run_python(str(INSTALLER_SCRIPT), "--list", "--json")
        self.assertEqual(proc_list.returncode, 0, proc_list.stderr)
        listed = json.loads(proc_list.stdout)
        self.assertEqual({item["name"] for item in listed}, EXPECTED_SKILLS)

        proc_default_dry = run_python(str(INSTALLER_SCRIPT), "--dry-run")
        self.assertEqual(proc_default_dry.returncode, 0, proc_default_dry.stderr)
        for name in EXPECTED_SKILLS:
            self.assertIn(name, proc_default_dry.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            dry_target = Path(tmp) / "never-created"
            proc_dry = run_python(str(INSTALLER_SCRIPT), "--dry-run", "--target", str(dry_target))
            self.assertEqual(proc_dry.returncode, 0, proc_dry.stderr)
            self.assertFalse(dry_target.exists(), "--dry-run must not create target directories")

    def test_installer_copies_to_temp_target_and_enforces_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target_all = Path(tmp) / "installed-all"
            proc = run_python(str(INSTALLER_SCRIPT), "--target", str(target_all))
            self.assertEqual(proc.returncode, 0, proc.stderr)

            for name in EXPECTED_SKILLS:
                src_md = SKILLS_DIR / name / "SKILL.md"
                dst_md = target_all / name / "SKILL.md"
                self.assertTrue(dst_md.is_file(), f"Installed SKILL.md missing: {dst_md}")
                self.assertEqual(src_md.read_bytes(), dst_md.read_bytes())

            self.assertTrue(
                (target_all / "h3-2d-action-master" / "references" / "sakuga-and-actiongraft.md").is_file()
            )
            self.assertTrue(
                (target_all / "moss-k2-art-director" / "references" / "moss-k2-workflows.md").is_file()
            )

            # Without --force, existing skill directories must not be silently overwritten.
            proc_conflict = run_python(str(INSTALLER_SCRIPT), "--target", str(target_all))
            self.assertNotEqual(proc_conflict.returncode, 0)

            # With --force, re-installing converges cleanly.
            proc_force = run_python(str(INSTALLER_SCRIPT), "--target", str(target_all), "--force")
            self.assertEqual(proc_force.returncode, 0, proc_force.stderr)

            # Subset install copies only the requested skill.
            target_one = Path(tmp) / "installed-one"
            proc_one = run_python(
                str(INSTALLER_SCRIPT),
                "--skills",
                "h3-2d-action-master",
                "--target",
                str(target_one),
            )
            self.assertEqual(proc_one.returncode, 0, proc_one.stderr)
            self.assertEqual([p.name for p in target_one.iterdir()], ["h3-2d-action-master"])
            self.assertTrue(
                (target_one / "h3-2d-action-master" / "references" / "sakuga-and-actiongraft.md").is_file()
            )

            # Unknown skill name fails cleanly.
            proc_unknown = run_python(
                str(INSTALLER_SCRIPT),
                "--skills",
                "does-not-exist",
                "--target",
                str(target_one),
            )
            self.assertNotEqual(proc_unknown.returncode, 0)

    def test_hygiene_scanner_passes_cleanly(self) -> None:
        proc = run_python(str(HYGIENE_SCRIPT), "--root", str(REPO_ROOT))
        self.assertEqual(proc.returncode, 0, proc.stdout + "\n" + proc.stderr)
        self.assertIn("0 issues", proc.stdout)

    def test_github_ci_example_and_no_workflows_dir(self) -> None:
        self.assertTrue((REPO_ROOT / ".github" / "ci.yml.example").is_file())
        self.assertFalse(
            (REPO_ROOT / ".github" / "workflows").exists(),
            "Keep CI template at .github/ci.yml.example unless workflow scope is explicitly enabled",
        )


if __name__ == "__main__":
    unittest.main()
