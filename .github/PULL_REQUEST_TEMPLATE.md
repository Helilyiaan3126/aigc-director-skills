## 改动说明 (What & Why)
- 目标与最小改动摘要：
- 关联 Issue / 讨论：

## 涉及范围
- [ ] `skills/<skill-name>/`（新增或修订技能 / `references/`）
- [ ] `skills-manifest.json`（清单元数据同步）
- [ ] `scripts/install_skills.py` 或 `scripts/check_hygiene.py`
- [ ] `tests/test_skills.py`（单测补充或更新）
- [ ] `README.md` / `README_EN.md` / 工程配套文档

## 验证证据 (Verification)
- 运行环境（例如 `Python 3.12 / Windows` 或 `Python 3.12 / Ubuntu`）：
- `python -m unittest discover -s tests -v` 结果：
- `python scripts/install_skills.py --dry-run` 结果：
- `python scripts/check_hygiene.py --root .` 结果：

## 合并前自检清单 (Checklist)
- [ ] 已运行 `python -m unittest discover -s tests -v` 且全部通过
- [ ] 已运行 `python scripts/check_hygiene.py --root .` 且返回 `0 issues`
- [ ] 已运行 `gitleaks detect --no-git --source . --redact` 且无泄露告警
- [ ] 确认本次 Diff 零本机绝对路径、零真实姓名/主机名、零私有项目专名、零密钥或内部点文件
- [ ] 新增或修改技能已同步更新 `skills-manifest.json`、[`README.md`](../README.md) 与 [`README_EN.md`](../README_EN.md)
- [ ] 确认未误建 `.github/workflows/`（除非明确在具备 `workflow` scope 的前提下启用 CI）
