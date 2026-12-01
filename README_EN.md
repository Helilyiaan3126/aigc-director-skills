# AIGC Director Workflows & Interactive Tutorial Agent Skills (`aigc-director-skills`)

**English** | [简体中文](./README.md)

![Status: Archived Snapshot](https://img.shields.io/badge/Status-Archived%20Snapshot-6e7781)
![Visibility: Public](https://img.shields.io/badge/Visibility-Public-2ea043)
![Skills: 5 Production Packs](https://img.shields.io/badge/Skills-5%20Production%20Packs-1f6feb)
![Python: 3.10+ Stdlib](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3776ab)
![License: MIT](https://img.shields.io/badge/License-MIT-8957e5)
![Hygiene: Zero Local Paths](https://img.shields.io/badge/Hygiene-Zero%20Local%20Paths-0078d4)

> **Archival Notice**: This repository was archived as a read-only public snapshot on 2026-12-01. Ongoing personal workflow and director Agent Skills are now maintained in a unified private single-source repository. The five MIT-licensed skill packs and stdlib installer in this snapshot remain intact for reference and offline testing.

> **One-Line Positioning**: An open-source collection of **Agent Skills** for AI coding and creative assistants (Claude Code, Codex, Antigravity, T3 Code) that encodes battle-tested director storyboard gates, MiniMax H3 hard constraints, two-stage MOSS-Image + Krea 2 art keyframes, 16GB 2D anime combat calibration, and audio-to-interactive-HTML tutorial authoring into portable, unit-tested Markdown packs.
>
> **Why encode hard-won pitfalls into Skills instead of re-prompting every session?** Just like a film crew checks a call sheet and safety checklist before rolling cameras, ad-hoc chat instructions—such as MiniMax H3's strict `17*k+5` frame grid, banning slow-motion words when `H3_speed_slider_1.1` is loaded, or calling `POST /free` before swapping MOSS and Krea 2 on 16GB VRAM—vanish across sessions or drift silently. Versioning verified constraints, anti-patterns, and checklists as Skills alongside our companion compiler/runtime [`minimax-h3-profile-engine`](https://github.com/Helilyiaan3126/minimax-h3-profile-engine) ensures every agent enforces the exact same engineering floor on every new shot.

---

## Table of Contents

- [1. Workflow Overview & Dual Tracks](#1-workflow-overview--dual-tracks)
- [2. Five-Skill Matrix & Deep Breakdown](#2-five-skill-matrix--deep-breakdown)
- [3. 5-Minute Quick Start & Verification](#3-5-minute-quick-start--verification)
- [4. Repository Directory Map & Ignore Boundaries](#4-repository-directory-map--ignore-boundaries)
- [5. Authoring New Skills & Validation Gates](#5-authoring-new-skills--validation-gates)
- [6. Known Boundaries, Companion Repos & License](#6-known-boundaries-companion-repos--license)
- [7. Supporting Documentation Index](#7-supporting-documentation-index)

---

## 1. Workflow Overview & Dual Tracks

This repository curates **5 standalone, self-authored, general-purpose skills** organized into two decoupled tracks: an end-to-end **AIGC Director Production Pipeline** (4 interoperable skills) and a **Technical Tutorial Authoring Side-Track** (1 standalone skill).

```mermaid
flowchart LR
    IDEA["Concept, Character Bible<br/>& Shot Breakdown"] --> SB["write-h3-storyboard-prompt<br/>(900-1150 char prompt & <=4 ref slice gate)"]
    IDEA --> ART["moss-k2-art-director<br/>(MOSS-Image + Krea 2 two-stage keyframes & signage)"]
    ART -- "3/4 battle-readiness keyframe" --> ACT["h3-2d-action-master<br/>(16GB 2D Sakuga LoRA stack & 5s/10s rhythm)"]
    SB -- "Final prompt + clean slices" --> PIPE["run-minimax-h3-profile-pipeline<br/>(17*k+5 frame grid / mult-32 / read-only profiles)"]
    ACT -- "local_h3_2d_combat_768p / fl2va" --> PIPE
    PIPE --> ENG["minimax-h3-profile-engine / ComfyUI<br/>Render + standalone RelayVSR 2K audio-safe upscale"]

    AUDIO["Course / Walkthrough Audio<br/>or Raw Transcript + Real Screenshots"] --> HTML["compile-audio-into-html-tutorial<br/>(Single spine + 5-9 button hotspots + 5-part cards)"]
    HTML --> DOC["Zero-Dependency Single-File HTML Tutorial<br/>(Double-click offline + keyboard tour)"]
```

### Core Terminology

- **Agent Skills**: Standardized domain instruction packs rooted at `SKILL.md` with **YAML Frontmatter** describing activation triggers, loaded on demand without bloating global system prompts.
- **Ref2VA (Reference-to-Video-Audio)**: MiniMax H3 mode that synthesizes 24fps synchronized video and audio conditioned on up to 4 mutually exclusive character/scene/detail reference slices.
- **FL2VA (First/Last-Frame-to-Video-Audio)**: MiniMax H3 mode locking opening (and optional closing) keyframes for strict composition and style fidelity.
- **Read-Only Profile**: Immutable `*.profile.json` pipeline recipes maintained in `minimax-h3-profile-engine`, preventing ad-hoc ComfyUI node edits that break reproducibility.

---

## 2. Five-Skill Matrix & Deep Breakdown

| Skill Name | Track | Primary Triggers | Key Hard Constraints & Guardrails | Source |
| :--- | :--- | :--- | :--- | :--- |
| **`write-h3-storyboard-prompt`** | AIGC Pre-Production | Writing H3 shot prompts & slicing camera-matched refs | 900–1150 CJK char sweet spot; zero wardrobe repetition; no lens focal lengths; `<=4` mutually exclusive angle-pure slices | [`SKILL.md`](./skills/write-h3-storyboard-prompt/SKILL.md) |
| **`moss-k2-art-director`** | AIGC Keyframe Art | Crisp CJK/bilingual signage, gouache/cel stills, battle keyframes | Mandatory `POST /free` on 16GB VRAM swap; Stage 2 `denoise <= 0.32` preserves text; no double-distilled LoRA stacking | [`SKILL.md`](./skills/moss-k2-art-director/SKILL.md) + [`workflows`](./skills/moss-k2-art-director/references/moss-k2-workflows.md) |
| **`h3-2d-action-master`** | AIGC 2D Action | 2D anime sakuga & fast melee LoRA/sampler tuning | Cap non-turbo LoRA sum `<=1.25` at `768p` to prevent night blackout; `ActionGraft` never stacked on `Singularity v2`; 10s 5-shot pacing | [`SKILL.md`](./skills/h3-2d-action-master/SKILL.md) + [`sakuga`](./skills/h3-2d-action-master/references/sakuga-and-actiongraft.md) |
| **`run-minimax-h3-profile-pipeline`** | AIGC Execution | Profile selection, compile-gate checks & failure recovery | Strict `17*k+5` frame grid (`39..362`); mult-32 dimensions; no slow-mo phrases with `speed_slider`; disable dynamic VRAM on AdaLN stalls | [`SKILL.md`](./skills/run-minimax-h3-profile-pipeline/SKILL.md) |
| **`compile-audio-into-html-tutorial`** | Tutorial Authoring | Converting course/demo recordings into interactive HTML guides | 100% real screenshots (never redrawn UI); 5–9 per-button hotspots; fixed 5-part breakdown cards; zero hedging prose | [`SKILL.md`](./skills/compile-audio-into-html-tutorial/SKILL.md) |

### 1. `write-h3-storyboard-prompt` — Storyboard Prompt & Reference Slicing Gate
- **When to use**: Before queueing any new MiniMax H3 shot.
- **Inputs**: Character Bible, target camera angle/aspect ratio, and explicit opening-frame inventory.
- **Hard rules**: Lead with painterly texture + style LoRA trigger; keep body focused purely on action, expression, and camera motion inside 900–1150 Chinese characters; ban real camera focal lengths (`35mm`/`50mm`) that trigger 3D plastic degradation; never contradict elements already visible in Frame 1 (write a visible exit motion instead of negations); keep negative prompts intact (no blanket `ConditioningZeroOut`); match reference crop geometry strictly to target camera angle (`<=4` exclusive slots).
- **Deliverable**: Gate-checked storyboard prompt paired with clean, borderless, angle-pure reference slices.

### 2. `moss-k2-art-director` — MOSS-Image + Krea 2 Two-Stage Art Direction
- **When to use**: Generating scenes with legible Chinese/bilingual signage, 2D anime combat opening keyframes for MiniMax H3 FL2VA, or Krea 2 Style Reference extensions.
- **Inputs**: Local ComfyUI endpoint (`${COMFYUI_URL}`, default `http://127.0.0.1:8188`), MOSS-Image (OpenMOSS 5B) and Krea 2 checkpoints/LoRAs, and workflow JSONs in `${H3_WORKFLOWS_DIR}/moss-k2/`.
- **Hard rules**: Issue `POST /free` (`{"unload_models": true, "free_memory": true}`) when switching between MOSS (`qwen3.5_9b`) and Krea 2 (`qwen3vl_4b` + 12.9 GiB DiT) on 16GB VRAM; never stack `moss_image_sft_4step_v2.0` onto `moss_image_sft_turbo_int8_convrot`; hold Stage 2 `denoise <= 0.28` for small signage boxes or `0.30–0.32` for painterly finish; frame combat keyframes in crisp 3/4 battle-readiness stances with verified weapon counts.
- **Deliverable**: Stripe-free, typography-accurate 1.2MP artistic stills and FL2VA-ready opening keyframes.

### 3. `h3-2d-action-master` — Local 16GB 2D Sakuga & High-Tempo Combat Calibration
- **When to use**: Configuring MiniMax H3 2D/martial-arts LoRAs, debugging `768p` dark-scene blackout or static cutout standoffs, and structuring 5s (`124f`) or 10s (`243f`) 5-shot fight scripts.
- **Inputs**: Opening combat keyframe (FL2VA) or 4-slot character references (Ref2VA), plus `has_adaln = False` audited `.safetensors` LoRAs under `${H3_MODELS_DIR}/`.
- **Hard rules**: Cap stacked non-turbo LoRAs around `<=1.25` (`0.55/0.35/0.35`) with stock `fp16` VAE at `1344x768` and keep illuminated anchors in night prompts; apply `H3_ActionGraft_v1` only to `Cobijada`/base models (never `Singularity v2`/`PRISM`); pair `H3_Combat_V2` strictly with `res_multistep/simple` or `euler/beta`; balance opponent aura color tags and re-declare left/right positions after close-ups.
- **Deliverable**: Calibrated 16GB 2D combat stack parameters, 5-shot timing blueprint, and audio-preserving 2K RelayVSR upscale recipe.

### 4. `run-minimax-h3-profile-pipeline` — Read-Only Profile Dispatch & Troubleshooting
- **When to use**: Submitting shots to [`minimax-h3-profile-engine`](https://github.com/Helilyiaan3126/minimax-h3-profile-engine) and diagnosing compiler rejections or sampling stalls.
- **Inputs**: Shot list (duration, aspect ratio, first-frame lock requirement, 2D action mode, 2K delivery flag) and live profile catalog via `GET ${H3_ENGINE_URL}/api/profiles`.
- **Hard rules**: Never hand-edit ComfyUI nodes; enforce `17*k+5` frame counts (`39..362`, e.g., `124` for 5s, `192` for 8s) and multiples of 32 for width/height; exclude slow-motion phrasing whenever `H3_speed_slider_1.1` is active; use `shift_video`/`shift_audio` on `MiniMaxH3SigmaShift`; keep 2K upscaling isolated on `relayvsr_2k`; resolve 8-step Larry AdaLN stalls by disabling dynamic VRAM scheduling rather than applying unstable local AdaLN reuse patches.
- **Deliverable**: Reproducible, compile-verified MiniMax H3 clips and audio-preserving 2K masters.

### 5. `compile-audio-into-html-tutorial` — Audio-to-Interactive Single-File HTML Tutorial
- **When to use**: Turning recorded classes, technical meetings, or hands-on software walkthroughs into self-contained interactive HTML study guides.
- **Inputs**: Raw audio or unpolished verbatim transcript plus genuine software/interface screenshots.
- **Hard rules**: Preserve technical terms, shortcuts, and numeric values verbatim during transcription; distill 1 single spine per lesson with exceptions appended afterwards; use 100% real screenshots (never fabricate UI diagrams); slice each interactive diagram into 5–9 individual button-level hotspots opening a ~95% viewport zoom/pan viewer with arrow-key touring; enforce the fixed 5-part explanation card below every visual plus cropped sub-images and transferability notes; ban defensive hedging and third-person classroom recaps.
- **Deliverable**: A single self-contained HTML file with inlined CSS/JS, zero CDN dependencies, and full keyboard-driven interactive walkthroughs.

---

## 3. 5-Minute Quick Start & Verification

> **Prerequisites**: Python `3.10+` (standard library only, zero external packages) and Git. Installing skills and running all tests require **no GPU and no ComfyUI installation**.

### 1. Clone and Run Full Verification Suite

```bash
git clone https://github.com/Helilyiaan3126/aigc-director-skills.git
cd aigc-director-skills

# Run all manifest, frontmatter, link, installer, and hygiene unit tests
python -m unittest discover -s tests -v

# Inspect skill catalog and preview installation without touching disk
python scripts/install_skills.py --list
python scripts/install_skills.py --dry-run
```

### 2. Install into Your AI Coding Agent

`scripts/install_skills.py` supports preset agent directories, custom `--target` paths, subset installs (`--skills`), dry runs (`--dry-run`), and explicit overwrites (`--force`):

```bash
# Install for Claude Code (~/.claude/skills/)
python scripts/install_skills.py --agent claude-code

# Install for Codex (~/.codex/skills/)
python scripts/install_skills.py --agent codex

# Install for Antigravity (~/.gemini/skills/)
python scripts/install_skills.py --agent antigravity

# Install into workspace-local .agents/skills/ (T3 Code / shared project skills)
python scripts/install_skills.py --agent t3-code

# Install a subset to any custom directory
python scripts/install_skills.py --skills write-h3-storyboard-prompt run-minimax-h3-profile-pipeline --target /path/to/custom-skills
```

### 3. Environment Variables ([`.env.example`](./.env.example))

All local paths have been stripped in favor of portable environment variables (copy `.env.example` to git-ignored `.env` if you run the companion pipelines locally):

| Variable | Default / Example | Used By | Purpose |
| :--- | :--- | :--- | :--- |
| `H3_ENGINE_ROOT` | `/path/to/minimax-h3-profile-engine` | `run-minimax-h3-profile-pipeline` | Local checkout of `minimax-h3-profile-engine` |
| `H3_ENGINE_URL` | `http://127.0.0.1:8199` | `run-minimax-h3-profile-pipeline` | Profile engine workbench & `/api/profiles` endpoint |
| `COMFYUI_URL` | `http://127.0.0.1:8188` | `moss-k2-art-director`, `h3-2d-action-master` | Local ComfyUI server (used for `POST /free` VRAM clearing) |
| `H3_MODELS_DIR` | `/path/to/ComfyUI/models` | `moss-k2-art-director`, `h3-2d-action-master` | ComfyUI checkpoints, VAEs, text encoders, and LoRAs root |
| `H3_WORKFLOWS_DIR` | `/path/to/workflows` | `moss-k2-art-director`, `h3-2d-action-master` | Exported ComfyUI API JSON workflow directory |
| `H3_PROMPT_STUDIO_DIR` | `/path/to/workspace/.agents/skills/h3-prompt-studio` | `write-h3-storyboard-prompt` | Optional external topic-routing prompt skill directory |

---

## 4. Repository Directory Map & Ignore Boundaries

```text
aigc-director-skills/
├── README.md                              # Primary Simplified Chinese documentation
├── README_EN.md                           # Full English documentation (this file)
├── AGENTS.md                              # AI assistant engineering contract & guardrails
├── CONTRIBUTING.md                        # Contribution rules, skill authoring & CI activation
├── CHANGELOG.md                           # Release history
├── LICENSE                                # MIT License (© 2026 HeLilyian3126)
├── .env.example                           # Placeholder environment variable template
├── .gitignore                             # Excludes .env, model weights, media, caches
├── skills-manifest.json                   # Machine-readable catalog for all 5 skills
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md           # PR self-check template
│   └── ci.yml.example                     # GitHub Actions CI template (copy to workflows/ to enable)
├── scripts/
│   ├── install_skills.py                  # Cross-platform stdlib installer
│   └── check_hygiene.py                   # Portable stdlib hygiene & secret scanner
├── skills/
│   ├── compile-audio-into-html-tutorial/SKILL.md
│   ├── write-h3-storyboard-prompt/SKILL.md
│   ├── run-minimax-h3-profile-pipeline/SKILL.md
│   ├── h3-2d-action-master/
│   │   ├── SKILL.md
│   │   └── references/sakuga-and-actiongraft.md
│   └── moss-k2-art-director/
│       ├── SKILL.md
│       └── references/moss-k2-workflows.md
└── tests/
    └── test_skills.py                     # Stdlib unittest suite (manifest/frontmatter/links/installer/hygiene)
```

---

## 5. Authoring New Skills & Validation Gates

Before opening a pull request that adds or updates a skill (see [`CONTRIBUTING.md`](./CONTRIBUTING.md)):

1. **Valid YAML Frontmatter**: Include `name` (exact directory match) and a descriptive `description` (`>= 20` characters) at the top of `skills/<name>/SKILL.md`.
2. **Manifest Sync**: Register the skill, its `references/`, `triggers`, `prerequisites`, and `env_vars` in [`skills-manifest.json`](./skills-manifest.json).
3. **Zero Broken Relative Links & Zero Hidden Files**: Every Markdown relative link across the repo must resolve inside the repo; remove any tool-specific dotfiles.
4. **Placeholder-Only Paths**: Never commit local drive paths, usernames, hostnames, private repo slugs, or client identifiers.
5. **Pass All Three Local Gates**:

```bash
python -m unittest discover -s tests -v
python scripts/check_hygiene.py --root .
gitleaks detect --no-git --source . --redact
```

---

## 6. Known Boundaries, Companion Repos & License

1. **Methodology Pack Only**: This repository ships Agent Skills, metadata, installer tooling, and validation tests—no model weights (`.safetensors`), raw media, or ComfyUI custom-node binaries are bundled.
2. **Companion Profile Runtime**: Pair `run-minimax-h3-profile-pipeline` with [`minimax-h3-profile-engine`](https://github.com/Helilyiaan3126/minimax-h3-profile-engine) for automated `17*k+5` validation, approval queues, and local/cloud ComfyUI execution.
3. **Hardware Benchmark Scope**: Measured timings in `moss-k2-art-director` and `h3-2d-action-master` reflect a single RTX 4070 Ti SUPER (16GB VRAM) with 32GB DDR5 RAM; latency scales with GPU tier while LoRA conflict rules and blackout guards remain general.
4. **License**: Released under the **[MIT License](./LICENSE)** (`Copyright (c) 2026 HeLilyian3126`).

---

## 7. Supporting Documentation Index

| Document | Audience | Contents |
| :--- | :--- | :--- |
| [`README.md`](./README.md) | Chinese Readers | Primary Simplified Chinese guide |
| [`AGENTS.md`](./AGENTS.md) | AI Assistants | Directory ownership, hygiene red lines, mandatory verification commands |
| [`CONTRIBUTING.md`](./CONTRIBUTING.md) | Contributors | Branching, commit conventions, skill review checklist, CI setup |
| [`CHANGELOG.md`](./CHANGELOG.md) | All Users | Release notes and sanitization scope |
| [`skills-manifest.json`](./skills-manifest.json) | Automation / Scripts | Structured manifest for all 5 skills and supported agents |
| [`.env.example`](./.env.example) | Local Operators | Placeholder env vars for ComfyUI and `minimax-h3-profile-engine` |
| [`.github/ci.yml.example`](./.github/ci.yml.example) | Maintainers | GitHub Actions workflow template (unittest + hygiene + gitleaks) |
