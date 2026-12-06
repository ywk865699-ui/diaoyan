# 统一评分表

> 生成时间：2026-12-06T13:48:31+08:00　口径：references/scoring-rubric.md v1
> 候选数：7　排序依据：归一化总分

## 1. 总分

| 排名 | 仓库 | 总分 | 归一化 | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | 证据覆盖率 | 最低置信维度 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [alibaba/open-code-review](https://github.com/alibaba/open-code-review) | 71.97/100 | 72 | 3.97 | 11 | 13 | 13 | 10 | 9 | 8 | 4 | 88% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 2 | [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 64.65/100 | 64.7 | 2.65 | 10 | 13 | 7 | 11 | 9 | 8 | 4 | 83% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 3 | [The-PR-Agent/pr-agent](https://github.com/The-PR-Agent/pr-agent) | 63.88/100 | 63.9 | 0.88 | 12 | 12 | 9 | 10 | 9 | 8 | 3 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 4 | [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) | 63.03/100 | 63 | 3.53 | 13 | 12 | 7 | 9 | 8 | 8 | 2.5 | 88% | E1（1 项：D8） |
| 5 | [github/github-mcp-server](https://github.com/github/github-mcp-server) | 60.47/100 | 60.5 | 3.97 | 8 | 12 | 5 | 9 | 9 | 9 | 4.5 | 88% | E1（1 项：D4） |
| 6 | [yusufkaraaslan/Skill_Seekers](https://github.com/yusufkaraaslan/Skill_Seekers) | 52.53/100 | 52.5 | 3.53 | 9 | 11 | 6 | 5 | 8 | 7 | 3 | 83% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 7 | [stanford-oval/storm](https://github.com/stanford-oval/storm) | 51.15/100 | 51.1 | 2.65 | 12 | 11 | 8 | 5 | 3 | 7 | 2.5 | 100% | E1（2 项：D5,D8） |

## 2. 逐项依据

### alibaba/open-code-review — 原始分 71.97 / 归一化 72（`22cfc246ee`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.97/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 11/15 | E2 | 11/15 | `cmd/opencodereview/review_cmd.go:85-121`<br>能自主跑一次评审，但选题/范围需人工给 | -3 需人工给 diff/范围；-1 重试有上限，无跨会话自愈 | medium |
| D3 源码审查能力 | 13/15 | E2 | 13/15 | `internal/reviewtask/task.go:118-159`<br>评审流程/工具/会话实现深，结论由 LLM 生成 | -2 评审结论依赖 LLM，规则确定性有限 | medium |
| D4 证据可靠性 | 13/15 | E2 | 13/15 | `internal/session/resume.go:21-60`<br>manifest/会话记录可追溯，但无证据等级 | -2 无 E0–E3 证据等级 | medium |
| D5 实际执行与验证能力 | 10/15 | E2 | 10/15 | `facts.tests.present=true`<br>测试多，但本轮未运行 | -3 测试未执行；-2 需 Go 构建/LLM key | medium |
| D6 持续迭代能力 | 10/10 | E2 | 9/10 | `facts.commit_date=2026-12-04`<br>2026-12-04 仍有提交 | — | medium |
| D7 WorkBuddy 适配性 | 8/10 | E2 | 8/10 | `cmd/opencodereview/root.go:56-66`<br>Go 单二进制，跨平台；配置 provider 较重 | -2 provider/model 配置成本高 | medium |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `internal/session/resume.go:82-98`<br>读本地仓库/写会话文件，权限面可控 | -1 写会话文件与本地仓库状态，需目录约束 | medium |

> 备注：本轮最接近“可恢复证据型审查”的项目：resume identity + fingerprint 复用值得直接借鉴。

### langchain-ai/langgraph — 原始分 64.65 / 归一化 64.7（`1947e3b587`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 2.65/15 | criteria_hits 命中率；M10=false（仅通用 uv/Python CLI，无 Windows 专项证据） | — | — |
| D2 自主调研能力 | 10/15 | E2 | 10/15 | `libs/langgraph/langgraph/pregel/main.py:457`<br>提供编排原语，不提供调研策略 | -5 无搜索/评审策略，需使用者自建图 | medium |
| D3 源码审查能力 | 13/15 | E2 | 13/15 | `libs/langgraph/langgraph/pregel/main.py:1480-1503`<br>图执行与检查点实现深 | -2 无检索/审查能力 | medium |
| D4 证据可靠性 | 7/15 | E2 | 7/15 | `libs/langgraph/langgraph/pregel/main.py:1480-1503`<br>状态可追溯，但不记录外部证据来源 | -6 无外部证据/来源台账；-2 无证据等级 | medium |
| D5 实际执行与验证能力 | 11/15 | E2 | 11/15 | `facts.tests.present=true`<br>测试多，但本轮未运行 | -3 测试未执行；-1 需安装 LangChain 依赖 | medium |
| D6 持续迭代能力 | 10/10 | E2 | 9/10 | `facts.commit_date=2026-12-04`<br>2026-12-04 仍有提交 | — | medium |
| D7 WorkBuddy 适配性 | 8/10 | E2 | 8/10 | `libs/langgraph/langgraph/pregel/main.py:457`<br>Python 库，易接入；但要自己写图 | -2 库而非 agent 入口，需自建编排 | medium |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `libs/checkpoint/langgraph/checkpoint/base/__init__.py:200`<br>无危险模式；依赖面较大 | -1 依赖面较大 | medium |

> 备注：只作为状态机/检查点底座，不是调研系统。

### The-PR-Agent/pr-agent — 原始分 63.88 / 归一化 63.9（`c5af43a14f`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 0.88/15 | criteria_hits 命中率；M10=false（仅通用 pip/CLI，无 Windows 专项证据） | — | — |
| D2 自主调研能力 | 12/15 | E2 | 12/15 | `pr_agent/commands/pr_reviewer.py:487-520`<br>能自动完成一次评审，但需平台上下文 | -2 需 PR 与平台 token，不能独立选题；-1 无跨仓库批量调研 | medium |
| D3 源码审查能力 | 12/15 | E2 | 12/15 | `pr_agent/algo/pr_processing.py:223-300`<br>diff 处理与平台适配实现深，结论仍由 LLM 生成 | -2 评审结论依赖 LLM，确定性规则少；-1 无源码语义索引 | medium |
| D4 证据可靠性 | 9/15 | E2 | 9/15 | `pr_agent/commands/pr_reviewer.py:568-580`<br>评论带文件/行，但无证据等级 | -4 无 claim→证据 台账；-2 失败通知可追踪，但不构成证据链 | medium |
| D5 实际执行与验证能力 | 10/15 | E2 | 10/15 | `facts.tests.present=true`<br>测试多，但本轮未运行 | -3 测试未执行；-2 需 LLM key + Git 平台 | medium |
| D6 持续迭代能力 | 10/10 | E2 | 9/10 | `facts.commit_date=2026-12-05`<br>2026-12-05 仍有提交 | — | medium |
| D7 WorkBuddy 适配性 | 8/10 | E2 | 8/10 | `pr_agent/commands/pr_reviewer.py:338`<br>Python CLI，可接入；但平台/provider 配置重 | -2 provider/model 组合多，Windows 配置成本高 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `pr_agent/commands/pr_reviewer.py:568-580`<br>会写 PR 评论；代码面与供应链宽 | -1 默认向 PR 发布评论，副作用需约束；-1 831 文件、telemetry/servers 多入口，维护面大 | medium |

> 备注：最强的是 diff 预算打包与指纹幂等，不是评审质量本身。

### assafelovic/gpt-researcher — 原始分 63.03 / 归一化 63（`38bfe6814e`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.53/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 13/15 | E2 | 13/15 | `gpt_researcher/skills/researcher.py:395-431`<br>有规划→并发检索→汇总闭环 | -1 依赖外部搜索 API，缺 key 时能力受限；-1 子查询失败只过滤空结果，无重规划/自纠错 | medium |
| D3 源码审查能力 | 12/15 | E2 | 12/15 | `gpt_researcher/skills/researcher.py:551-695`<br>检索编排实现完整，但核心答案仍由 LLM 生成 | -2 无确定性候选筛选/评分，质量依赖 prompt 与模型；-1 无仓库源码审查 | medium |
| D4 证据可靠性 | 7/15 | E2 | 7/15 | `gpt_researcher/agent.py:705-721`<br>有 URL 级来源，无行号级证据 | -5 引用只能追到网页，不能追到句/段/行；-3 无证据等级与未验证标注 | medium |
| D5 实际执行与验证能力 | 9/15 | E2 | 9/15 | `facts.tests.present=true`<br>有测试与 CLI，但本轮未运行 | -4 测试未执行；-2 端到端需 LLM+搜索 key，未在 WorkBuddy 跑通 | medium |
| D6 持续迭代能力 | 8/10 | E2 | 8/10 | `facts.commit_date=2026-11-28`<br>更新活跃，但抽象层随功能膨胀 | -2 retriever/MCP/skills 多层抽象，维护成本上升 | medium |
| D7 WorkBuddy 适配性 | 8/10 | E2 | 8/10 | `gpt_researcher/agent.py:364`<br>Python 包 + CLI，可被 agent 调用 | -2 依赖较多，且需要 LLM 与搜索服务 key | medium |
| D8 安全性与维护性 | 3/5 | E1 | 2.5/5 | `gpt_researcher/skills/researcher.py:890`<br>默认联网抓取，依赖面较大 | -1 默认可抓取任意 URL，缺域名白名单；-1 依赖面未完整审计 | low |

> 备注：可借鉴的是查询规划与并发检索循环，不是它的引用/证据模型。

### github/github-mcp-server — 原始分 60.47 / 归一化 60.5（`0f01201313`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.97/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 8/15 | E2 | 8/15 | `pkg/github/search.go:70-107`<br>单点工具层，无自主规划/循环 | -5 只提供搜索工具，没有目标分解、查询迭代或结果反思；-2 无重试/空结果补救策略，错误直接上抛 | medium |
| D3 源码审查能力 | 12/15 | E2 | 12/15 | `pkg/github/search.go:23-63`<br>搜索实现真实且参数完整，但不做源码审查 | -2 搜索是单次 REST 调用，无排序/聚合/去重逻辑；-1 无仓库源码读取与符号分析 | medium |
| D4 证据可靠性 | 5/15 | E1 | 5/15 | `pkg/github/search.go:103-107`<br>返回原始 API 结果，无证据台账 | -6 无 path:line 级证据，只有 URL/JSON；-4 无证据等级、未验证标记或来源映射 | low |
| D5 实际执行与验证能力 | 9/15 | E2 | 9/15 | `facts.tests.present=true`<br>有测试文件，但本轮未运行项目 | -4 测试存在但未执行，退出码未知；-2 需 GitHub token/网络，未在本机跑通 | medium |
| D6 持续迭代能力 | 9/10 | E2 | 9/10 | `facts.commit_date=2026-12-04`<br>提交活跃（2026-12-04），工具面稳定 | -1 单点工具，扩展需改 Go 代码 | medium |
| D7 WorkBuddy 适配性 | 9/10 | E2 | 9/10 | `pkg/github/search.go:54-63`<br>MCP 标准入口，MIT，可直接挂载 | -1 Windows 本地需预编译二进制或 Docker，未实测 | medium |
| D8 安全性与维护性 | 5/5 | E2 | 4.5/5 | `pkg/github/search.go:54-63`<br>只读注解 + public scope，权限最小 | — | medium |

> 备注：工具层项目：价值在 MCP 接口与只读权限模型，不在调研流程。

### yusufkaraaslan/Skill_Seekers — 原始分 52.53 / 归一化 52.5（`4aed91194d`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.53/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 9/15 | E2 | 9/15 | `src/skill_seekers/cli/main.py:90-136`<br>需指定来源与命令，编排有限 | -4 需人工指定抓取源与参数；-2 resume 未实现，长任务中断不可恢复 | medium |
| D3 源码审查能力 | 11/15 | E2 | 11/15 | `src/skill_seekers/cli/unified_codebase_analyzer.py:1-45`<br>抓取/解析实现多，质量依赖模板与 LLM | -3 产物质量依赖模板/LLM，缺确定性校验；-1 代码审查深度有限 | medium |
| D4 证据可靠性 | 6/15 | E2 | 6/15 | `src/skill_seekers/cli/quality_checker.py:207`<br>产出 skill 文档，无来源级证据台账 | -6 无 path:line 证据链；-3 无未验证标注 | medium |
| D5 实际执行与验证能力 | 5/15 | E2 | 5/15 | `facts.tests.present=true`<br>测试存在，但主链路未跑通 | -5 测试未执行；-5 未安装依赖/未生成 skill | medium |
| D6 持续迭代能力 | 8/10 | E2 | 8/10 | `facts.commit_date=2026-11-27`<br>更新活跃，但模块膨胀 | -2 3152 文件、cli 百余模块，维护成本高 | medium |
| D7 WorkBuddy 适配性 | 7/10 | E2 | 7/10 | `src/skill_seekers/cli/main.py:90-136`<br>Python CLI 可接入，但依赖重 | -3 依赖多、安装重 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `src/skill_seekers/cli/main.py:136`<br>抓取任意站点、文件写入面大 | -2 默认抓取外部站点并写大量文件 | medium |

> 备注：典型的“功能很多、承诺大于实现”：resume 是打印占位，不能作为续跑底座。

### stanford-oval/storm — 原始分 51.15 / 归一化 51.1（`fb951af774`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 2.65/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 12/15 | E2 | 12/15 | `knowledge_storm/storm_wiki/engine.py:341-430`<br>固定四阶段自动跑通，但不能动态改策略 | -2 阶段与顺序硬编码，不能按调研目标重组；-1 对话终止依赖固定话术匹配 | medium |
| D3 源码审查能力 | 11/15 | E2 | 11/15 | `knowledge_storm/storm_wiki/modules/knowledge_curation.py:204-222`<br>检索/问答主要是 prompt 链，确定性处理少 | -3 问题生成、回答均由 LLM 完成，无规则兜底；-1 无仓库源码审查 | medium |
| D4 证据可靠性 | 8/15 | E2 | 8/15 | `knowledge_storm/storm_wiki/modules/storm_dataclass.py:65-80`<br>URL+snippet 可追溯，但无行号与等级 | -5 证据粒度是网页片段，不能定位到源码行；-2 无证据等级/未验证标注 | medium |
| D5 实际执行与验证能力 | 5/15 | E1 | 5/15 | `facts.tests.present=false`<br>无测试目录，本轮未运行 | -6 无自动化测试；-4 未安装依赖/未跑主流程 | low |
| D6 持续迭代能力 | 3/10 | E2 | 3/10 | `facts.commit_date=2025-09-30`<br>最后提交 2025-09-30，已 14.2 个月 | -7 14.2 个月无提交，依赖与服务兼容性风险高 | medium |
| D7 WorkBuddy 适配性 | 7/10 | E2 | 7/10 | `knowledge_storm/storm_wiki/engine.py:341`<br>Python 包可安装，但依赖 dspy/检索服务 | -3 安装链较重，需 LLM 与检索后端 | medium |
| D8 安全性与维护性 | 3/5 | E1 | 2.5/5 | `knowledge_storm/storm_wiki/modules/knowledge_curation.py:214`<br>默认联网检索，依赖面未审计 | -1 默认联网检索任意 URL；-1 依赖面未完整审计 | low |

> 备注：机制价值高（多视角提问、阶段级续跑），但项目已停更，只能借鉴设计。

## 3. 覆盖率

| 仓库 | 证据覆盖率 | 关键文件命中率 | 入口脚本执行率 | 未验证事项数 | 入口脚本 | 成功执行(含非入口) |
|---|---|---|---|---|---|---|
| alibaba/open-code-review | 88% (7/8) | 0% (0/12) | 0% (0/7) | 2 | 7 | 2 |
| langchain-ai/langgraph | 83% (5/6) | 12% (1/8) | 0% (0/1) | 2 | 1 | 2 |
| The-PR-Agent/pr-agent | 100% (8/8) | 0% (0/12) | 0% (0/7) | 2 | 7 | 2 |
| assafelovic/gpt-researcher | 88% (7/8) | 0% (0/12) | 0% (0/7) | 2 | 7 | 2 |
| github/github-mcp-server | 88% (7/8) | 11% (1/9) | 100% (0/0) | 2 | 0 | 2 |
| yusufkaraaslan/Skill_Seekers | 83% (5/6) | 0% (0/12) | 0% (0/7) | 2 | 7 | 2 |
| stanford-oval/storm | 100% (8/8) | 0% (0/12) | 0% (0/6) | 2 | 6 | 2 |

> 覆盖率衡量“我们知道多少”，不衡量“它有多好”。覆盖率低的高分必须视为低置信结论。
> 关键文件命中率 = 已读文件 ∩ facts.key_files / key_files；入口脚本执行率按命令中的脚本名与实际入口匹配，非入口脚本的成功执行只计入末列。
