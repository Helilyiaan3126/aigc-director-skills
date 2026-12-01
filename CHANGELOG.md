# 版本演进记录 (`CHANGELOG.md`)

本文件遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 约定记录 **`aigc-director-skills`** 的主要变更。

## [0.1.1] - 2026-12-01

### Changed
- 在中英文 README 顶部补充只读归档公告：本仓库保留为历史公开快照，个人活跃工作方式与导演 Agent Skills 已整合迁入统一私有单源总仓维护。

## [0.1.0] - 2026-12-01

### 新增 (Added)
- 首次公开发布 **`aigc-director-skills`** 开源 Agent Skills 合集，精选收录 5 项纯自研通用技能：
  - `write-h3-storyboard-prompt`：MiniMax H3 分镜 Prompt 甜区写法与按机位精确参考切片门禁。
  - `moss-k2-art-director`：16GB 显存本地 ComfyUI 下 MOSS-Image + Krea 2 双阶段艺术静帧、中文招牌与战斗关键帧导演规程（附 `references/moss-k2-workflows.md`）。
  - `h3-2d-action-master`：16GB 显存 2D 动漫作画与高节奏打斗 LoRA 标定、5s/10s 多拍节奏与 2K RelayVSR 方案（附 `references/sakuga-and-actiongraft.md`）。
  - `run-minimax-h3-profile-pipeline`：联动 `minimax-h3-profile-engine` 的只读 Profile 选型、`17*k+5` 帧网格硬校验与 AdaLN 卡死排障规程。
  - `compile-audio-into-html-tutorial`：录音/转写稿提炼单一主线并生成零依赖、单键互动热区与五段式精讲单文件 HTML 教程的方法论。
- 新增机器可读清单 [`skills-manifest.json`](./skills-manifest.json)，统一标注 5 项技能的触发场景、前置依赖、环境变量与适用 Agent（Claude Code / Codex / Antigravity / T3 Code）。
- 新增跨平台零依赖安装脚本 [`scripts/install_skills.py`](./scripts/install_skills.py)，支持 `--agent`、`--target`、`--skills`、`--list`、`--dry-run` 与 `--force`。
- 新增纯标准库自动化校验测试套件 [`tests/test_skills.py`](./tests/test_skills.py) 与便携卫生扫描脚本 [`scripts/check_hygiene.py`](./scripts/check_hygiene.py)。
- 补齐开源配套工程文件：中文主文档 [`README.md`](./README.md)、英文完整文档 [`README_EN.md`](./README_EN.md)、[`AGENTS.md`](./AGENTS.md)、[`CONTRIBUTING.md`](./CONTRIBUTING.md)、[`.env.example`](./.env.example)、[`.github/PULL_REQUEST_TEMPLATE.md`](./.github/PULL_REQUEST_TEMPLATE.md)、[`.github/ci.yml.example`](./.github/ci.yml.example) 与 MIT [`LICENSE`](./LICENSE)。

### 安全与脱敏清洗 (Security & Hygiene)
- 彻底清除所有本机绝对盘符路径、用户目录、私有项目/剧目样例名与内部追踪标记文件，统一抽象为 `${H3_ENGINE_ROOT}`、`${H3_ENGINE_URL}`、`${COMFYUI_URL}`、`${H3_MODELS_DIR}`、`${H3_WORKFLOWS_DIR}` 等可配置环境变量。
- 修复跨技能参考中的外部缺失相对链接，确保全仓 Markdown 相对路径零断链。
- 仓库通过 `check_hygiene.py`、`repo_hygiene.py`、`gitleaks` 与空白目录盲拆复现四重校验。
