# AIGC 导演工作流与交互教程 Agent 技能包 (`aigc-director-skills`)

[English](./README_EN.md) | **简体中文**

![Status: Archived Snapshot](https://img.shields.io/badge/Status-Archived%20Snapshot-6e7781)
![Visibility: Public](https://img.shields.io/badge/Visibility-Public-2ea043)
![Skills: 5 Production Packs](https://img.shields.io/badge/Skills-5%20Production%20Packs-1f6feb)
![Python: 3.10+ Stdlib](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3776ab)
![License: MIT](https://img.shields.io/badge/License-MIT-8957e5)
![Hygiene: Zero Local Paths](https://img.shields.io/badge/Hygiene-Zero%20Local%20Paths-0078d4)

> **归档公告（Archived Snapshot）**：本仓库已于 2026-12-01 转为只读历史快照归档（不再在此接受新变更）。后续活跃的个人工作方式与导演 Agent Skills 已统一整合进作者维护的私有单源技能仓。本快照中的 5 项技能与安装脚本仍可按 MIT 协议离线使用与单测。

> **定位一句话**：一套面向 AI 编程与创作助手（Claude Code、Codex、Antigravity、T3 Code）的开源 **Agent Skills（智能体技能包）** 合集，将专业导演分镜门禁、MiniMax H3 硬约束防踩坑、MOSS + Krea 2 双阶段美术关键帧、2D 动漫打斗作画标定，以及录音转交互式单文件 HTML 教程的方法论封装成可按需加载、可单测校验的工程化技能。
>
> **为什么要把踩坑经验写进 Skill，而不是每次在对话框里临时提醒？** 就像剧组开机前必须先核对场记单与安全规程，对话里口头叮嘱的硬约束（例如 MiniMax H3 严格的 `17*k+5` 帧网格、加载调速 LoRA 时严禁出现慢动作词、16GB 显存串行切换 MOSS 与 Krea 2 前必须 `POST /free`）只要换一个会话就会遗忘或被模型悄悄改写。把实拍验证过的边界、反模式和验收清单沉淀成版本化 Skill，再与开源执行底座 [`minimax-h3-profile-engine`](https://github.com/Helilyiaan3126/minimax-h3-profile-engine) 联动，才能让不同 Agent 在每个新镜头里稳定守住同一套工程底线。

---

## 目录导航

- [一、工作流全景与两条主线](#一工作流全景与两条主线)
- [二、五大技能矩阵与单技能深度拆解](#二五大技能矩阵与单技能深度拆解)
- [三、5 分钟安装与单测验证（Quick Start）](#三5-分钟安装与单测验证quick-start)
- [四、仓库目录地图与忽略边界](#四仓库目录地图与忽略边界)
- [五、自研 Skill 编写规范与校验门禁](#五自研-skill-编写规范与校验门禁)
- [六、已知边界、协同仓与开源协议](#六已知边界协同仓与开源协议)
- [七、配套文档索引](#七配套文档索引)

---

## 一、工作流全景与两条主线

本仓库收录 **5 项纯自研通用技能**，分为两条互不耦合的实用主线：**AIGC 导演制片链路**（4 项技能上下游串联）与**录音转交互式教学网页旁路**（1 项独立技能）。

```mermaid
flowchart LR
    IDEA["素材、Character Bible<br/>与分镜构思"] --> SB["write-h3-storyboard-prompt<br/>(900–1150 字分镜与 <=4 参考切片门禁)"]
    IDEA --> ART["moss-k2-art-director<br/>(MOSS-Image + Krea 2 双阶段关键帧与中文招牌)"]
    ART -- "3/4 战斗开场关键帧" --> ACT["h3-2d-action-master<br/>(16GB 2D 作画 LoRA 叠权与 5s/10s 节奏标定)"]
    SB -- "定稿 Prompt + 精确切片" --> PIPE["run-minimax-h3-profile-pipeline<br/>(17*k+5 帧网格 / 32 倍数 / 只读 Profile 调度)"]
    ACT -- "local_h3_2d_combat_768p / fl2va" --> PIPE
    PIPE --> ENG["minimax-h3-profile-engine / ComfyUI<br/>渲染成片 + 独立 RelayVSR 2K 保音轨超分"]

    AUDIO["课程 / 实操讲解录音<br/>或原始转写稿 + 真机截图"] --> HTML["compile-audio-into-html-tutorial<br/>(单一主线提炼 + 5–9 单键热区 + 五段式精讲)"]
    HTML --> DOC["零外部依赖单文件 HTML 教程<br/>(双击直开 + 键盘导览)"]
```

### 关键术语速览（首次出现必译）

- **Agent Skills（智能体技能包）**：以 `SKILL.md` 为入口、以 **YAML Frontmatter（YAML 前置元数据）** 声明触发条件的标准化领域指令包，Agent 按需读取而非塞满全局系统提示词。
- **Ref2VA（Reference-to-Video-Audio，多参考图音画同步生成）**：以最多 4 张互斥角色/场景/局部切片为条件，直接产出 24fps 音画同步视频的 MiniMax H3 模式。
- **FL2VA（First/Last-Frame-to-Video-Audio，首尾帧锁定音画生成）**：以精准开场关键帧锁死首帧构图与画风的视频生成模式。
- **Profile（只读固化工作流配置档）**：在 `minimax-h3-profile-engine` 中以 `*.profile.json` 固化的已验收管线配置，避免现场手改 ComfyUI 节点导致基线漂移。
- **VRAM（Video RAM，显卡显存）**：本仓本地标定数据基于单卡 16GB VRAM（RTX 4070 Ti SUPER）与 32GB 内存实测得出。

---

## 二、五大技能矩阵与单技能深度拆解

| 技能名称 | 所属主线 | 核心触发场景 | 最关键硬约束 / 防踩坑亮点 | 源文件 |
| :--- | :--- | :--- | :--- | :--- |
| **`write-h3-storyboard-prompt`** | AIGC 导演前置 | 新镜头分镜定稿、参考图按机位切片 | 字数甜区 900–1150 中文字；不复读服饰；禁写实拍焦段；`<=4` 图互斥精确切片 | [`SKILL.md`](./skills/write-h3-storyboard-prompt/SKILL.md) |
| **`moss-k2-art-director`** | AIGC 美术关键帧 | 清晰中文招牌排版、双阶段绘本/动漫静帧 | 16GB 切模型前必调 `POST /free`；Stage 2 `denoise <= 0.32` 保文字；禁双重蒸馏 | [`SKILL.md`](./skills/moss-k2-art-director/SKILL.md) + [`workflows`](./skills/moss-k2-art-director/references/moss-k2-workflows.md) |
| **`h3-2d-action-master`** | AIGC 2D 打斗 | 2D 动漫作画与高节奏武打镜头配置 | `768p` 非 Turbo LoRA 总和 `<=1.25` 防黑屏；`ActionGraft` 禁叠 `Singularity v2`；10s 5 镜节奏 | [`SKILL.md`](./skills/h3-2d-action-master/SKILL.md) + [`sakuga`](./skills/h3-2d-action-master/references/sakuga-and-actiongraft.md) |
| **`run-minimax-h3-profile-pipeline`** | AIGC 执行调度 | 选固化 Profile 跑 H3 视频与 2K 超分 | 帧数锁定 `17*k+5`（39–362 帧）；宽高 32 倍数；`speed_slider` 禁慢动作词；关动态显存解 AdaLN 卡死 | [`SKILL.md`](./skills/run-minimax-h3-profile-pipeline/SKILL.md) |
| **`compile-audio-into-html-tutorial`** | 教学文档旁路 | 录音/转写稿重构为可交互网页教程 | 100% 真机截图禁假造；单图 5–9 个单键独立框；固定五段式精讲；零防御性废话 | [`SKILL.md`](./skills/compile-audio-into-html-tutorial/SKILL.md) |

### 1. `write-h3-storyboard-prompt` — 分镜 Prompt 与参考切片门禁
- **触发时机**：每个 MiniMax H3 新镜头进入生成队列前。
- **必须输入**：Character Bible（角色设定集）、目标机位（角度/景别/画幅）、首帧已有元素清单。
- **硬约束**：段首放画风质感词与 LoRA 触发词；正文只写动作/表情/运镜且控制在 900–1150 字；严禁写 `35mm`/`50mm` 诱发 3D 塑料退化；禁对首帧已有物件写“没有/空”，必须写成可见离场动作；不把负向提示词无脑 `ConditioningZeroOut` 清零；90° 横拍禁喂纵深消失点，不露头中近景禁喂带大头四视图，互斥绑定 `<=4` 张。
- **产出物**：通过 10 项出队自检清单的分镜 Prompt 与精确无黑边参考切片组合。

### 2. `moss-k2-art-director` — MOSS-Image + Krea 2 双阶段美术导演
- **触发时机**：需要带清晰中文/双语招牌的复杂排版插画、喂给 H3 FL2VA 的 2D 打斗开场关键帧，或用 Krea 2 Style Reference 锁定既有画风。
- **必须输入**：ComfyUI（`${COMFYUI_URL}`，默认 `http://127.0.0.1:8188`）、MOSS-Image（OpenMOSS 5B）与 Krea 2 模型权重及工作流 JSON。
- **硬约束**：Stage 1（MOSS 锁版式与文字，~8–10 秒）切 Stage 2（Krea 2 提质感，~14–16 秒）之间必须发 `POST /free` 清显存；MOSS 使用 `EmptyFlux2LatentImage`（16 倍数）且严禁把 `4step_v2.0` LoRA 叠在 `turbo` 单文件上；小号中文字招牌 Stage 2 `denoise <= 0.28`；喂给打斗视频的关键帧须构图为 3/4 战斗预备姿并核对兵器数量。
- **产出物**：无条纹、文字可读且质感真实的 1.2MP 级美术静帧或开场关键帧。

### 3. `h3-2d-action-master` — 16GB 本地 2D 动漫作画与高速打斗标定
- **触发时机**：配置 MiniMax H3 2D/动作开源 LoRA 栈、排查 768p 夜景黑屏或纸片人对峙、编写 5 秒（124 帧）与 10 秒（243 帧）5 镜打斗分镜。
- **必须输入**：MOSS+K2 开场关键帧（FL2VA 路线）或 4 槽角色参考图（Ref2VA 路线），以及 `${H3_MODELS_DIR}/` 中经 `has_adaln = False` 校验的 `.safetensors` LoRA。
- **硬约束**：`1344x768` 下非 Turbo LoRA 叠权总和压在 `<=1.25`（如 `0.55/0.35/0.35`）并配合原版 `fp16` VAE，夜景禁用纯黑白闪帧词；`H3_ActionGraft_v1` 仅叠于 `Cobijada` 或底模，禁叠 `Singularity v2`/`PRISM`；`H3_Combat_V2` 必须用 `res_multistep/simple` 或 `euler/beta`；双方特效色词配平防串色，特写切回全景必重申左右站位防 180° 越轴。
- **产出物**：已标定的 FL2VA/Ref2VA 2D 打斗工作流参数、多拍时间轴分镜与保音轨 2K RelayVSR 成片配置。

### 4. `run-minimax-h3-profile-pipeline` — 只读固化 Profile 执行与排障
- **触发时机**：把定稿分镜提交给 [`minimax-h3-profile-engine`](https://github.com/Helilyiaan3126/minimax-h3-profile-engine) 渲染，或排查编译失败与采样卡死。
- **必须输入**：镜头列表（时长、画幅、是否锁首帧、是否 2D 动作、是否 2K 交付）与 `${H3_ENGINE_URL}/api/profiles` 实时清单。
- **硬约束**：绝对不手改 ComfyUI 节点；帧数必落 `17*k+5`（39–362 帧，如 5 秒 124 帧、8 秒 192 帧）；宽高必为 32 倍数；启用 `H3_speed_slider_1.1` 时 Prompt 严禁出现慢动作词；`MiniMaxH3SigmaShift` 字段名为 `shift_video` / `shift_audio`；2K 交付必须独立走 `relayvsr_2k`；8 步档卡在 Larry 节点 AdaLN 搬运时关闭动态显存调度，严禁打本地 AdaLN 查表补丁。
- **产出物**：零手改节点、一次性通过编译门禁并留档耗时的视频与 2K 超分成片。

### 5. `compile-audio-into-html-tutorial` — 录音转单文件交互 HTML 教程
- **触发时机**：将课程、会议或实操软件讲解录音/转写稿沉淀为可直接离线发给学习者的单文件 HTML 网页教程。
- **必须输入**：原始录音或未提前润色的转写稿、真机界面截图与裁剪子图。
- **硬约束**：转写阶段保留原术语与数值不做顺句；每课只保留 1 条主线，例外全挂主线之后；100% 真机截图禁假造前端；每张互动图拆分到 5–9 个独立单键热区，点击展开 95% 视口沉浸子窗并支持键盘左右键导览；每个控件固定输出“它是什么 / 中文译名与含义 / 技术原理 / 本节点作用 / 整体意义与技巧”五段式精讲 + 真实裁剪子图 + 触类旁通拓展；零防御性措辞、禁“讲师说/学员问”第三人称复述。
- **产出物**：内联样式与脚本、不依赖外部 CDN 与本地绝对路径、双击即开的交互式单文件 HTML 教程。

---

## 三、5 分钟安装与单测验证（Quick Start）

> **前置环境**：Python `3.10+`（仅使用标准库，零第三方 pip 依赖）与 Git。安装技能与运行校验单测**不需要 GPU、不需要 ComfyUI**。

### 1. 克隆并跑通全套校验单测

```bash
git clone https://github.com/Helilyiaan3126/aigc-director-skills.git
cd aigc-director-skills

# 运行全部结构、Frontmatter、断链、安装器与脱敏校验单测
python -m unittest discover -s tests -v

# 预览技能清单与默认安装计划（不写入任何文件）
python scripts/install_skills.py --list
python scripts/install_skills.py --dry-run
```

### 2. 一键安装到你使用的 AI Agent

支持通过 `scripts/install_skills.py` 按预设或自定义 `--target` 跨平台安装（如需覆盖旧版本请加 `--force`，如需只装部分技能可加 `--skills <name>...`）：

```bash
# 安装到 Claude Code (~/.claude/skills/)
python scripts/install_skills.py --agent claude-code

# 安装到 Codex (~/.codex/skills/)
python scripts/install_skills.py --agent codex

# 安装到 Antigravity (~/.gemini/skills/)
python scripts/install_skills.py --agent antigravity

# 安装到当前工作区 .agents/skills/（T3 Code / 项目级共享）
python scripts/install_skills.py --agent t3-code

# 安装指定技能到任意自定义或临时目录
python scripts/install_skills.py --skills write-h3-storyboard-prompt run-minimax-h3-profile-pipeline --target /path/to/custom-skills
```

> **手动复制方式**：也可以直接将 `skills/<skill-name>/` 整个文件夹复制到 `~/.claude/skills/`、`~/.codex/skills/`、`~/.gemini/skills/`（Windows 对应 `%USERPROFILE%\.claude\skills\` 等）或项目根目录的 `.agents/skills/`。

### 3. 环境变量配置说明（[`.env.example`](./.env.example)）

所有技能均已彻底剥离本机绝对路径，运行伴生 ComfyUI 或 Profile 引擎时可按需配置以下变量（本地复制 `.env.example` 为 `.env`，已被 `.gitignore` 忽略）：

| 变量名 | 默认值 / 示例 | 适用技能 | 说明 |
| :--- | :--- | :--- | :--- |
| `H3_ENGINE_ROOT` | `/path/to/minimax-h3-profile-engine` | `run-minimax-h3-profile-pipeline` | 配套 Profile 引擎本地仓库根目录 |
| `H3_ENGINE_URL` | `http://127.0.0.1:8199` | `run-minimax-h3-profile-pipeline` | 引擎 HTTP 审片台与 `/api/profiles` 接口地址 |
| `COMFYUI_URL` | `http://127.0.0.1:8188` | `moss-k2-art-director`、`h3-2d-action-master` | 本地 ComfyUI 服务地址（用于 `POST /free` 清显存） |
| `H3_MODELS_DIR` | `/path/to/ComfyUI/models` | `moss-k2-art-director`、`h3-2d-action-master` | ComfyUI 模型与 LoRA 权重目录 |
| `H3_WORKFLOWS_DIR` | `/path/to/workflows` | `moss-k2-art-director`、`h3-2d-action-master` | 导出的 ComfyUI API JSON 工作流模板目录 |
| `H3_PROMPT_STUDIO_DIR` | `/path/to/workspace/.agents/skills/h3-prompt-studio` | `write-h3-storyboard-prompt` | 可选：外部题材路由技能目录 |

---

## 四、仓库目录地图与忽略边界

```text
aigc-director-skills/
├── README.md                              # 简体中文主文档
├── README_EN.md                           # 英文完整对照文档
├── AGENTS.md                              # 给 AI 编程助手的中文工程契约与红线
├── CONTRIBUTING.md                        # 贡献规范、新增 Skill 指南与 CI 启用说明
├── CHANGELOG.md                           # 中文版本演进记录
├── LICENSE                                # MIT 开源协议 (© 2026 HeLilyian3126)
├── .env.example                           # 通用环境变量占位符模板
├── .gitignore                             # 严格屏蔽 .env、模型权重、大媒体与缓存
├── skills-manifest.json                   # 5 项技能的机器可读结构化清单
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md           # 中文 PR 自检清单
│   └── ci.yml.example                     # GitHub Actions CI 模板（需手动迁至 workflows 启用）
├── scripts/
│   ├── install_skills.py                  # 跨平台零依赖安装脚本 (--agent/--target/--dry-run/--force)
│   └── check_hygiene.py                   # 便携零依赖仓库脱敏与密钥安检脚本
├── skills/
│   ├── compile-audio-into-html-tutorial/
│   │   └── SKILL.md
│   ├── write-h3-storyboard-prompt/
│   │   └── SKILL.md
│   ├── run-minimax-h3-profile-pipeline/
│   │   └── SKILL.md
│   ├── h3-2d-action-master/
│   │   ├── SKILL.md
│   │   └── references/sakuga-and-actiongraft.md
│   └── moss-k2-art-director/
│       ├── SKILL.md
│       └── references/moss-k2-workflows.md
└── tests/
    └── test_skills.py                     # 纯标准库 unittest（清单/Frontmatter/断链/安装/脱敏全检）
```

> **Git 忽略与零污染红线**：本仓严格忽略 `.env`、`.agents/`、模型权重（`*.safetensors`/`*.ckpt`）、音视频素材（`*.mp4`/`*.wav`）、数据库与本地缓存；任何提交不得夹带真实本机绝对路径、私有账号或未脱敏客户信息。

---

## 五、自研 Skill 编写规范与校验门禁

向本仓新增或修订技能时，请遵守以下 5 条硬标准（详细协作流程见 [`CONTRIBUTING.md`](./CONTRIBUTING.md)）：

1. **合法 YAML Frontmatter**：每个 `skills/<skill-name>/SKILL.md` 顶部必须包含 `name`（与目录名完全一致）与不少于 20 字的 `description`（清晰描述触发条件与边界）。
2. **清单同步注册**：同步更新 [`skills-manifest.json`](./skills-manifest.json) 中的 `path`、`entry`、`references`、`triggers`、`prerequisites`、`env_vars` 与 `supported_agents`。
3. **零断链与零隐蔽文件**：所有相对 Markdown 链接必须指向仓内真实存在的文件，禁止残留隐藏的内部追踪点文件（如 `.*` 工具状态标记）。
4. **全占位符参数化**：涉及外部目录、端口、工作流路径一律使用 `${ENV_VAR}` 或 `<PLACEHOLDER>`，绝不写死本机盘符、用户目录或私有项目专名。
5. **提 PR 前三道命令全绿**：

```bash
python -m unittest discover -s tests -v
python scripts/check_hygiene.py --root .
gitleaks detect --no-git --source . --redact
```

---

## 六、已知边界、协同仓与开源协议

1. **纯方法论与工程约束包**：本仓库只提供 Agent Skills、结构化清单、跨平台安装器与自动化校验测试，**不打包** MiniMax H3 / MOSS-Image / Krea 2 / RelayVSR 模型权重或 ComfyUI 节点源码。
2. **配套执行引擎**：`run-minimax-h3-profile-pipeline` 与 [`minimax-h3-profile-engine`](https://github.com/Helilyiaan3126/minimax-h3-profile-engine) 深度配合使用，由引擎负责 `17*k+5` 编译门禁、审批队列与本地/云端 ComfyUI 调度。
3. **硬件实测口径**：`moss-k2-art-director` 与 `h3-2d-action-master` 中的秒级耗时与 LoRA 叠权上限基于 RTX 4070 Ti SUPER（16GB VRAM）+ 32GB 内存实测；不同显卡与显存容量下推理耗时会相应变化，但 LoRA 冲突与防黑屏规律通用。
4. **外部可选路由包**：`write-h3-storyboard-prompt` 支持衔接外部题材路由技能（`${H3_PROMPT_STUDIO_DIR}`），未安装时可直接按本仓内技能独立运行。
5. **开源协议**：本仓库采用 **[MIT License](./LICENSE)**（`Copyright (c) 2026 HeLilyian3126`）。

---

## 七、配套文档索引

| 文档 | 适用对象 | 核心内容 |
| :--- | :--- | :--- |
| [`README_EN.md`](./README_EN.md) | 英文开发者 | 同等技术深度的完整英文文档 |
| [`AGENTS.md`](./AGENTS.md) | AI 编程助手 | 目录归属、只读与防泄密红线、提交前强制校验命令 |
| [`CONTRIBUTING.md`](./CONTRIBUTING.md) | 开源贡献者 | 分支约定、新增 Skill 评审标准、启用云端 CI 指引 |
| [`CHANGELOG.md`](./CHANGELOG.md) | 所有用户 | 版本变更与首批上线技能记录 |
| [`skills-manifest.json`](./skills-manifest.json) | 自动化工具 / 脚本 | 5 项技能的机器可读元数据清单 |
| [`.env.example`](./.env.example) | 本地运行用户 | 伴生 ComfyUI / Profile 引擎环境变量占位符模板 |
| [`.github/ci.yml.example`](./.github/ci.yml.example) | 仓库维护者 | GitHub Actions 单测 + 卫生扫描 + Gitleaks 工作流模板 |
