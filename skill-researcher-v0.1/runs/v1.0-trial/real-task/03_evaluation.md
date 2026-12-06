# 统一评分表

> 生成时间：2026-12-06T20:18:34+08:00　口径：references/scoring-rubric.md v1
> 候选数：3　排序依据：归一化总分

## 1. 总分

| 排名 | 仓库 | 总分 | 归一化 | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | 证据覆盖率 | 最低置信维度 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [PyCQA/pyflakes](https://github.com/PyCQA/pyflakes) | 84.5/100 | 84.5 | 15 | 8 | 13 | 13 | 14 | 8 | 9 | 4.5 | 100% | E2（5 项：D2,D3,D6,D7,D8） |
| 2 | [PyCQA/flake8](https://github.com/PyCQA/flake8) | 79/100 | 79 | 15 | 10 | 13 | 11 | 10 | 8 | 8 | 4 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 3 | [PyCQA/autoflake](https://github.com/PyCQA/autoflake) | 70.41/100 | 70.4 | 10.91 | 8 | 12 | 10 | 9 | 8 | 8 | 4.5 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |

## 2. 逐项依据

### PyCQA/pyflakes — 原始分 84.5 / 归一化 84.5（`5324946c5d`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 15/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 8/15 | E2 | 8/15 | `pyflakes/api.py:115-135` [source]<br>`pyflakes/checker.py:876-885` [source]<br>CLI 只做一次检查，无自主动态调整或失败后重试；但路径递归和报告生成是完整闭环。 | — | medium |
| D3 源码审查能力 | 13/15 | E2 | 13/15 | `pyflakes/checker.py:876-885` [source]<br>`pyflakes/checker.py:1110-1114` [source]<br>README 声称的未使用 import / 未定义名称均能在核心检查器中定位到实现。 | — | medium |
| D4 证据可靠性 | 13/15 | E3 | 13/15 | `raw/pyflakes_e3.txt:1-3` [run_log]<br>`pyflakes/checker.py:876-885` [source]<br>运行环境：local<br>最小样例真实运行，输出带文件名、行、列；原始输出已保存。 | — | high |
| D5 实际执行与验证能力 | 14/15 | E3 | 14/15 | `raw/pyflakes_e3.txt:1-3` [run_log]<br>`pyflakes/api.py:166-185` [source]<br>运行环境：local<br>真实执行了 pyflakes CLI；退出码 1 与三条告警一致，但未运行完整测试套件。 | — | high |
| D6 持续迭代能力 | 8/10 | E2 | 8/10 | `facts.commit_date=2026-10-29` [?]<br>仓库近期仍在更新；不代表每个版本都兼容 Python 3.13。 | — | medium |
| D7 WorkBuddy 适配性 | 9/10 | E2 | 9/10 | `setup.py:14-17` [source]<br>`pyflakes/api.py:115-135` [source]<br>纯 Python CLI，无 Docker/数据库；入口和路径处理可在本机运行，但未在 WorkBuddy UI 内做端到端调用。 | — | medium |
| D8 安全性与维护性 | 5/5 | E2 | 4.5/5 | `LICENSE:1-5` [readme]<br>`pyflakes/test/test_imports.py:109-124` [test_source]<br>MIT 许可证；检查过程只读源码，测试中没有发现破坏性外部调用。 | — | medium |

> 备注：轻量任务唯一 E3：用最小样例验证未使用 import 与未定义名称；完整测试套件未运行。

### PyCQA/flake8 — 原始分 79 / 归一化 79（`1a50f8923b`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 15/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 10/15 | E2 | 10/15 | `src/flake8/main/cli.py:10-24` [source]<br>`src/flake8/checker.py:482-500` [source]<br>通过插件组合 pyflakes + pycodestyle，并在 Application 中汇总结果；无自主动态研究，但执行链完整。 | — | medium |
| D3 源码审查能力 | 13/15 | E2 | 13/15 | `src/flake8/plugins/pyflakes.py:70-90` [source]<br>`src/flake8/checker.py:482-500` [source]<br>入口、插件适配和检查器均有明确源码位置。 | — | medium |
| D4 证据可靠性 | 11/15 | E2 | 11/15 | `src/flake8/main/cli.py:10-24` [source]<br>`tests/integration/plugins/test_pyflakes.py:6-19` [test_source]<br>证据以源码为主；未执行，无法验证退出码和真实输出格式。 | — | medium |
| D5 实际执行与验证能力 | 10/15 | E2 | 10/15 | `src/flake8/main/cli.py:10-24` [source]<br>`tests/integration/plugins/test_pyflakes.py:6-19` [test_source]<br>有入口和集成测试源码，但本轮未安装依赖、未运行；不能称为已验证。 | — | medium |
| D6 持续迭代能力 | 8/10 | E2 | 8/10 | `facts.commit_date=2026-11-05` [?]<br>仓库近期仍有提交；本轮未验证维护响应时间。 | — | medium |
| D7 WorkBuddy 适配性 | 8/10 | E2 | 8/10 | `setup.cfg:30-43` [source]<br>纯 Python CLI，无强制 Docker；但依赖 pyflakes/pycodestyle，且未在 WorkBuddy 内实际调用。 | — | medium |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `LICENSE:1-5` [readme]<br>`setup.cfg:30-43` [source]<br>MIT 许可证；插件机制需要额外依赖，未做安全扫描。 | — | medium |

> 备注：只做源码审查，未安装依赖或执行；D5 不得升格为 E3。

### PyCQA/autoflake — 原始分 70.41 / 归一化 70.4（`8b019503c6`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 10.91/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 8/15 | E2 | 8/15 | `autoflake.py:1177-1186` [source]<br>`autoflake.py:1358-1390` [source]<br>CLI 能递归处理并修改文件，但不是自主调研代理；自动修复范围有限。 | — | medium |
| D3 源码审查能力 | 12/15 | E2 | 12/15 | `autoflake.py:563-610` [source]<br>未使用 import 的过滤和修复逻辑可在单文件主实现中定位。 | — | medium |
| D4 证据可靠性 | 10/15 | E2 | 10/15 | `autoflake.py:1358-1390` [source]<br>`test_autoflake.py:50-60` [test_source]<br>源码证据明确；但没有运行输出，退出码语义只有代码阅读。 | — | medium |
| D5 实际执行与验证能力 | 9/15 | E2 | 9/15 | `pyproject.toml:21-30` [source]<br>`test_autoflake.py:50-60` [test_source]<br>有 CLI 与测试源码，但本轮未安装依赖、未执行；不能称为已验证。 | — | medium |
| D6 持续迭代能力 | 8/10 | E2 | 8/10 | `facts.commit_date=2026-08-23` [?]<br>仓库近期有提交；本轮未核对 issue 或发布节奏。 | — | medium |
| D7 WorkBuddy 适配性 | 8/10 | E2 | 8/10 | `pyproject.toml:21-30` [source]<br>纯 Python CLI、依赖 pyflakes；未在 WorkBuddy 内调用。 | — | medium |
| D8 安全性与维护性 | 5/5 | E2 | 4.5/5 | `LICENSE:1-5` [readme]<br>`autoflake.py:1358-1390` [source]<br>MIT 许可证；自动修改文件有风险，但工具提供 --check 模式。 | — | medium |

> 备注：自动修复是加分项，但 M2 未定义名称检查不满足；未执行，D5 保持 E2。

## 3. 覆盖率

| 仓库 | 证据覆盖率 | 关键文件命中率 | 入口脚本执行率 | 未验证事项数 | 入口脚本 | 成功执行(含非入口) |
|---|---|---|---|---|---|---|
| PyCQA/pyflakes | 100% (6/6) | 50% (6/12) | 0% (0/6) | 2 | 6 | 0 |
| PyCQA/flake8 | 100% (6/6) | 27% (3/11) | 0% (0/3) | 3 | 3 | 0 |
| PyCQA/autoflake | 100% (6/6) | 67% (4/6) | 0% (0/4) | 3 | 4 | 0 |

> 覆盖率衡量“我们知道多少”，不衡量“它有多好”。覆盖率低的高分必须视为低置信结论。
> 关键文件命中率 = 已读文件 ∩ facts.key_files / key_files；入口脚本执行率按命令中的脚本名与实际入口匹配，非入口脚本的成功执行只计入末列。
