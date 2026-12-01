# 贡献指南与协作规范 (`CONTRIBUTING.md`)

欢迎为 **`aigc-director-skills`** 贡献改进、勘误或新的通用自研 Agent Skills。本仓库面向人类协作者与多类 AI 编程助手（Claude Code、Codex、Antigravity、T3 Code），仓库内安全边界与目录归属的唯一事实源见 [`AGENTS.md`](./AGENTS.md)。

---

## 一、分支命名与提交约定

1. **基于 `main` 创建短周期特性分支**（不直接向 `main` 强推业务改动）：
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feat/add-your-skill-name
   ```
   推荐前缀：`feat/`（新增技能或安装器能力）、`fix/`（修正约束/断链/脚本 Bug）、`docs/`（完善中英文文档）、`test/`（补充校验单测）、`chore/`（工程治理）。
2. **Conventional Commits 提交信息格式**：
   - `feat(skills): 新增 xxx 技能与参考手册`
   - `fix(h3-2d-action-master): 修正 768p LoRA 叠权上限说明`
   - `fix(installer): 修复自定义 target 目录空格路径处理`
   - `docs(readme): 同步更新中英文技能矩阵与环境变量表`
   - `test(skills): 补充参考图链接断链回归测试`

---

## 二、新增或修改 Skill 的 5 条准入标准

1. **纯自研且通用可复用**：只收录无私有客户绑定、无特定剧目资产耦合、经过真实场景验证的通用方法论技能。
2. **标准目录与 YAML Frontmatter**：
   - 路径固定为 `skills/<kebab-case-skill-name>/SKILL.md`；补充技术资料统一放在 `skills/<skill-name>/references/*.md`。
   - `SKILL.md` 顶部必须具备合法 YAML Frontmatter：
     ```yaml
     ---
     name: your-skill-name
     description: "一句话讲清何时触发、核心硬约束与上下游协作关系（不少于 20 字）。"
     ---
     ```
3. **彻底参数化脱敏**：所有外部路径、服务地址与工作流目录一律用 `${ENV_VAR}`（并同步写入 [`.env.example`](./.env.example)）或 `<PLACEHOLDER>` 表达，禁止出现本机绝对路径或隐私标识。
4. **同步清单与双语文档**：同步更新 [`skills-manifest.json`](./skills-manifest.json)、[`README.md`](./README.md) 与 [`README_EN.md`](./README_EN.md)，并核对 `tests/test_skills.py` 中的技能集合校验。
5. **零断链验证**：所有内部相对链接（如 `../moss-k2-art-director/SKILL.md` 或 `references/*.md`）必须指向仓内真实存在的文件。

---

## 三、提 PR 前必跑门禁

提交前在仓库根目录依次执行以下命令，确保全部通过：

```bash
# 1. 跑通全部标准库校验单测（清单一致性、YAML、断链、安装器、脱敏扫描）
python -m unittest discover -s tests -v

# 2. 验证安装器 dry-run 输出清晰且不误写磁盘
python scripts/install_skills.py --dry-run

# 3. 运行便携脱敏与密钥安检脚本（必须返回 0 issues）
python scripts/check_hygiene.py --root .

# 4. 使用 Gitleaks 复核零凭据泄露（若本机已安装 gitleaks）
gitleaks detect --no-git --source . --redact
```

---

## 四、如何启用云端 GitHub Actions CI

仓库默认将 CI 模板保存在 [`.github/ci.yml.example`](./.github/ci.yml.example)，未直接放入 `.github/workflows/`，以便无 `workflow` Token 权限的环境也能顺畅推送代码。

当仓库维护者准备开启 GitHub 云端自动校验时，只需使用具备 `workflow` 权限的账号执行以下两步即可生效：

```bash
mkdir -p .github/workflows
cp .github/ci.yml.example .github/workflows/ci.yml
```

启用后，每次推送或发起 PR 都会在 `ubuntu-latest` 上自动执行 `check_hygiene.py`、`unittest` 全套测试与 `gitleaks-action` 密钥扫描。
