# 候选发现记录

- 任务：本机 Python 静态检查 CLI
- 模式：轻量（默认）
- 搜索时间：2026-12-06 20:04–20:05（Asia/Tokyo）
- 工具：`scripts/gh_search.py`（GitHub REST Search API，无 token）
- 原始候选：`01_candidates.jsonl`（22 条）
- 搜索日志：`search_log.json`
- 原始命令输出：`evidence/search-run.log`

## 1. 查询与命中

| # | 查询 | 角度 | 总命中 | 返回 | 新增 |
|---|---|---|---:|---:|---:|
| 1 | `python unused imports linter cli stars:>=10 archived:false` | 能力 + 制品 | 0 | 0 | 0 |
| 2 | `pyflakes stars:>=10 archived:false` | 具体生态 | 24 | 8 | 8 |
| 3 | `flake8 stars:>=10 archived:false` | 具体生态 | 191 | 8 | 6 |
| 4 | `ruff python linter stars:>=10 archived:false` | 具体生态 | 17 | 8 | 8 |

- 去重后候选：**22**，满足轻量模式 ≤ 30。
- 第一组“能力 + 制品”查询返回 0，说明 GitHub 仓库搜索对自然语言组合词的召回不稳定；后三组用具体生态词补足。
- 一跳扩展：**未启用**（`expansion.enabled=false`，新增 0）。轻量模式下已有 22 个候选，不再为凑数扩展；扩展上限 10 的记录保存在 `search_log.json`。
- 没有 GitHub token：`has_token=false`；本轮搜索使用仓库搜索，不使用代码搜索。

## 2. 候选池与筛选

| # | 仓库 | Stars | 最近推送 | License | 来源 | 处理 |
|---:|---|---:|---|---|---|---|
| 1 | [PyCQA/flake8](https://github.com/PyCQA/flake8) | 3837 | 2026-11-04 | NOASSERTION（LICENSE 为 MIT） | search: pyflakes | **深审** |
| 2 | [DamnWidget/anaconda](https://github.com/DamnWidget/anaconda) | 2242 | 2022-08-12 | GPL-3.0 | search: pyflakes | 淘汰：老式编辑器插件，非 CLI |
| 3 | [PyCQA/pyflakes](https://github.com/PyCQA/pyflakes) | 1467 | 2026-10-28 | MIT | search: pyflakes | **深审 + E3 实跑** |
| 4 | [PyCQA/flake8-bugbear](https://github.com/PyCQA/flake8-bugbear) | 1126 | 2026-12-01 | MIT | search: pyflakes | 备选：flake8 插件，不独立满足 CLI 主目标 |
| 5 | [PyCQA/autoflake](https://github.com/PyCQA/autoflake) | 953 | 2026-11-04 | MIT | search: pyflakes | **深审** |
| 6 | [innogames/igcommit](https://github.com/innogames/igcommit) | 288 | 2023-07-24 | MIT | search: pyflakes | 淘汰：git hook 工具，目标不同 |
| 7 | [grantmcconnaughey/Flake8Rules](https://github.com/grantmcconnaughey/Flake8Rules) | 246 | 2023-11-24 | MIT | search: pyflakes | 淘汰：规则文档站，不是检查器 |
| 8 | [vorushin/sublimetext_python_checker](https://github.com/vorushin/sublimetext_python_checker) | 76 | 2012-10-17 | 无 | search: pyflakes | 淘汰：2012 年编辑器插件，无许可证 |
| 9 | [amontalenti/elements-of-python-style](https://github.com/amontalenti/elements-of-python-style) | 3464 | 2024-04-19 | 无 | search: flake8 | 淘汰：风格指南文档 |
| 10 | [wemake-services/wemake-python-styleguide](https://github.com/wemake-services/wemake-python-styleguide) | 2958 | 2026-12-04 | MIT | search: flake8 | 备选：完整风格指南，范围大于本任务 |
| 11 | [ml-tooling/best-of-python-dev](https://github.com/ml-tooling/best-of-python-dev) | 1321 | 2026-12-04 | CC-BY-SA-4.0 | search: flake8 | 淘汰：清单仓库，不是工具 |
| 12 | [DmytroLitvinov/awesome-flake8-extensions](https://github.com/DmytroLitvinov/awesome-flake8-extensions) | 1283 | 2026-12-05 | NOASSERTION | search: flake8 | 淘汰：清单仓库 |
| 13 | [nbQA-dev/nbQA](https://github.com/nbQA-dev/nbQA) | 1210 | 2026-11-30 | MIT | search: flake8 | 淘汰：notebook 专用，命中 X2 |
| 14 | [nvie/vim-flake8](https://github.com/nvie/vim-flake8) | 1065 | 2023-10-04 | BSD-2-Clause | search: flake8 | 淘汰：Vim 插件，不是独立 CLI |
| 15 | [astral-sh/ruff](https://github.com/astral-sh/ruff) | 51859 | 2026-12-06 | MIT | search: ruff | 备选：9742 个文件 / 约 153 万行，轻量模式不深审 |
| 16 | [alexfazio/plankton](https://github.com/alexfazio/plankton) | 380 | 2026-03-08 | MIT | search: ruff | 淘汰：偏 AI 代码质量/审查，需求不精确匹配 |
| 17 | [a5chin/python-uv](https://github.com/a5chin/python-uv) | 377 | 2026-12-06 | MIT | search: ruff | 淘汰：项目模板，不是检查工具 |
| 18 | [python-lsp/python-lsp-ruff](https://github.com/python-lsp/python-lsp-ruff) | 220 | 2026-09-08 | MIT | search: ruff | 淘汰：LSP 编辑器集成 |
| 19 | [kyegomez/Python-Package-Template](https://github.com/kyegomez/Python-Package-Template) | 203 | 2026-11-30 | MIT | search: ruff | 淘汰：项目模板 |
| 20 | [Apakottur/unref](https://github.com/Apakottur/unref) | 173 | 2026-12-04 | MIT | search: ruff | 备选：查未使用代码，不是未使用 import；未深审 |
| 21 | [inovintell/py-template](https://github.com/inovintell/py-template) | 94 | 2026-12-03 | Apache-2.0 | search: ruff | 淘汰：项目模板 |
| 22 | [sublimelsp/LSP-ruff](https://github.com/sublimelsp/LSP-ruff) | 62 | 2026-11-20 | MIT | search: ruff | 淘汰：Sublime LSP 集成 |

## 3. 决策

- **深审 3 个**：`pyflakes`、`flake8`、`autoflake`。理由：都直接服务“未使用 import / 未定义名称”，都有明确 CLI 入口，仓库规模适合轻量审查；`pyflakes` 还承担一次真实 E3 验证。
- **不深审 2 个**：`ruff` 能力更强但仓库约 153 万行，轻量模式明确不进入大仓库深审；`unref` 检查目标是“未使用代码”而不是 import，留作后续需求扩展。
- **另有 2 个扩展备选未深审**：`flake8-bugbear` 是 flake8 插件而不是独立 CLI；`wemake-python-styleguide` 范围大于本任务的“未使用 import / 未定义名称”，留作后续需求扩展。
- **淘汰 15 个**：编辑器插件、模板、清单、文档站、notebook 专用工具，均不满足 M3/M4 或 X2。

## 4. 未覆盖

- 未使用 GitHub 代码搜索（无 token，代码搜索可能 401）。
- 未执行 `--expand`；没有读取 README 的外部链接或同组织依赖。
- 没有检索 PyPI 下载量、CVE 或 issue 响应时间；这些不影响本轮基本链路验证。
