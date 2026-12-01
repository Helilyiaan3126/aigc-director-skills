# AGENTS.md — `aigc-director-skills`

面向在本仓库内协作的 AI 编程助手（T3 Code、Codex、Claude Code、Antigravity）的中文工程契约与唯一事实源。

## 1. 仓库定位与目录归属

本仓库是纯自研通用 AIGC 导演与交互教程 **Agent Skills（智能体技能包）** 开源仓，不包含模型权重、私密业务脚本或客户定制工作流。

| 目录 / 文件 | 职责与编辑边界 | 同步要求 |
| :--- | :--- | :--- |
| `skills/<skill-name>/` | 技能主体（`SKILL.md` 与可选 `references/*.md`）。每个技能必须包含合法 YAML Frontmatter（`name` 与 `description`）。 | 新增、重命名或增删 `references/` 文件时，必须同步更新 `skills-manifest.json` 与 `README.md` / `README_EN.md`。 |
| `skills-manifest.json` | 5 项技能与支持 Agent 的机器可读唯一清单真源。 | 必须与磁盘 `skills/` 目录保持严格 1 对 1 一致（由 `tests/test_skills.py` 强制校验）。 |
| `scripts/install_skills.py` | 跨平台零依赖安装器，支持 `--agent`、`--target`、`--skills`、`--dry-run`、`--force`、`--list`。 | 只使用 Python 3.10+ 标准库；不得静默覆盖已有目标目录，必须通过 `--force` 显式确认。 |
| `scripts/check_hygiene.py` | 便携零依赖仓库脱敏与密钥安检脚本。 | 保持离线可执行，严禁削弱敏感规则或放入真实敏感词。 |
| `tests/test_skills.py` | 纯标准库 `unittest` 套件，校验清单、YAML Frontmatter、全仓断链、安装器与卫生门禁。 | 必须保持 100% 离线、零 GPU 依赖，在空白临时目录（盲拆）下也能全绿通过。 |
| `.github/` | 中文 PR 模板与 `ci.yml.example`。 | **严禁创建 `.github/workflows/`**（除非维护者已在具备 `workflow` scope 的凭据下显式授权）。 |

## 2. 严禁触碰边界与防泄密红线

1. **严禁收录第三方或客户私有技能**：不得把私人工作流、特定客户项目、聊天工具或第三方社区搬运的技能合入本仓。
2. **零本机路径与零隐私词残留**：所有文档、技能、清单与测试中严禁出现本机绝对盘符路径、用户目录名、主机名、私有 HuggingFace 命名空间、真实姓名、API Key、Token 或特定私有剧目/商号名称；外部依赖路径一律写为 `${H3_ENGINE_ROOT}`、`${COMFYUI_URL}`、`${H3_MODELS_DIR}`、`${H3_WORKFLOWS_DIR}`、`<PROJECT_ASSETS_DIR>` 等环境变量或占位符。
3. **禁止残留内部追踪文件**：不得将隐藏的工具追踪点文件（`.*` 状态标记）、工具私有回传页脚或 `.env` 文件带入仓库。
4. **单文件体积与二进制红线**：不提交任何 `> 5 MB` 文件、模型权重（`.safetensors`/`.ckpt`）、媒体文件（`.mp4`/`.wav`）或二进制可执行程序（`.exe`/`.dll`）。
5. **只改本仓库内文件**：不得修改宿主机器的用户全局技能目录或外部工作区源文件。

## 3. 提交前强制校验命令

每次修改代码、技能或文档后，提交或发起 PR 前必须全部跑通以下检查：

```bash
python -m unittest discover -s tests -v
python scripts/install_skills.py --dry-run
python scripts/check_hygiene.py --root .
gitleaks detect --no-git --source . --redact
```

## 4. 配套文档

- 简体中文主说明：[`README.md`](./README.md)
- 英文完整说明：[`README_EN.md`](./README_EN.md)
- 贡献与评审规范：[`CONTRIBUTING.md`](./CONTRIBUTING.md)
- 版本演进记录：[`CHANGELOG.md`](./CHANGELOG.md)
