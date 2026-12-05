# 统一评分表

> 生成时间：2026-12-05T21:59:36+08:00　口径：references/scoring-rubric.md v1
> 候选数：6　排序依据：归一化总分

## 1. 总分

| 排名 | 仓库 | 总分 | 归一化 | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | 证据覆盖率 | 最低置信维度 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [NVIDIA/SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator) | 64.17/100 | 64.2 | 4.17 | 8 | 12 | 11 | 9 | 9 | 7 | 4 | 100% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 2 | [zjunlp/SkillNet](https://github.com/zjunlp/SkillNet) | 59.67/100 | 59.7 | 6.67 | 10 | 10 | 9 | 6 | 8 | 6 | 4 | 86% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 3 | [lingzhi227/agent-research-skills](https://github.com/lingzhi227/agent-research-skills) | 52/100 | 52 | 10 | 9 | 8 | 9 | 7 | 3 | 3 | 3 | 100% | E2（6 项：D2,D3,D4,D6,D7,D8） |
| 4 | [SkillAudit/skillaudit](https://github.com/SkillAudit/skillaudit) | 43.33/100 | 43.3 | 3.33 | 7 | 9 | 11 | 3 | 5 | 2 | 3 | 83% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |
| 5 | [py-sit/github-search-skill](https://github.com/py-sit/github-search-skill) | 42.17/100 | 42.2 | 9.17 | 5 | 4 | 7 | 6 | 2 | 5 | 4 | 86% | E2（6 项：D2,D3,D4,D6,D7,D8） |
| 6 | [huggingface/upskill](https://github.com/huggingface/upskill) | 40.83/100 | 40.8 | 0.83 | 5 | 8 | 7 | 6 | 7 | 4 | 3 | 67% | E2（7 项：D2,D3,D4,D5,D6,D7,D8） |

## 2. 逐项依据

### NVIDIA/SkillEvaluator — 原始分 64.17 / 归一化 64.2（`b05a3290d0`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 4.17/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 8/15 | E2 | 8/15 | `README.md:224-239`<br>`skills/skillevaluator/SKILL.md:15-17`<br>三层自动评估 + CI 模板，Tier1 可无 Key 全自动；Tier3 需沙箱与 provider | -4 Tier3 需 Docker 与 provider，目标环境无法全自动；-3 不覆盖仓库发现与横向比较 | medium |
| D3 源码审查能力 | 12/15 | E2 | 12/15 | `src/skillevaluator/validators/quality_score.py:1-30`<br>`facts.tree.loc_total=680987`<br>1030 行质量评分器 + 500+ 静态规则 + 730 个测试文件，实现扎实且可直接阅读 | -2 评估维度针对 SKILL.md 质量，不含实现正确性验证；-1 部分检查依赖外部二进制扫描器 | medium |
| D4 证据可靠性 | 11/15 | E2 | 11/15 | `README.md:150-153`<br>`src/skillevaluator/validators/quality_score.py:7-13`<br>分数 + 等级 + findings，且显式声明 publication evidence 为 INCOMPLETE；扫描器缺失时非零退出，不把'没查到'当'通过' | -2 无 file:line 级引用规范；-2 无覆盖率概念 | medium |
| D5 实际执行与验证能力 | 9/15 | E2 | 9/15 | `README.md:36-39`<br>`facts.tests.count=730`<br>PyPI 分发 + 11 项 CI 检查 + 730 个测试文件；本机未安装，未实测 | -6 未安装验证，'能跑'仍属文档声称 | medium |
| D6 持续迭代能力 | 10/10 | E2 | 9/10 | `facts.commit_date=2026-12-04`<br>`facts.repo_meta.stars=4820`<br>审查前一日仍在提交、4820 star、有论文/博客/CI 模板，维护最活跃 | — | medium |
| D7 WorkBuddy 适配性 | 7/10 | E2 | 7/10 | `README.md:150-153`<br>`skills/skillevaluator/SKILL.md:5`<br>Apache-2.0、pip 可装、Tier1 无需 Docker 与 Key；但全量需外部扫描器，frontmatter 含非标准字段 | -2 全量 Tier1 需 SkillSpector/Gitleaks/Bandit 等外部二进制；-1 SKILL.md 含 license/compatibility/metadata 等非 WorkBuddy 标准字段 | medium |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `facts.risk.hits=46`<br>`src/skillevaluator/validators/quality_score.py:1-2`<br>Apache-2.0 + SPDX 头、以安全评估为本职；46 处风险命中集中在 scripts/ 与 CHANGELOG | -1 风险命中需逐条处置（脚本自带 os.system/exec） | medium |

> 备注：分数最高的候选，但需求匹配度仅覆盖'评分'一环；脚本判定 D（不能作为主方案），报告中作为评估层组件讨论

### zjunlp/SkillNet — 原始分 59.67 / 归一化 59.7（`edfbda23ac`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 6.67/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 10/15 | E2 | 10/15 | `skills/skillnet/SKILL.md:19-32`<br>`skillnet-ai/src/skillnet_ai/evaluator.py:237-247`<br>search/create/evaluate/analyze/route 全链路 SDK，且评估阶段会自动发现并执行 skill 脚本；但评估依赖模型 API | -3 评估与创建依赖模型 API，无 Key 时链路中断；-2 无跨轮次记忆与结论沉淀 | medium |
| D3 源码审查能力 | 10/15 | E2 | 10/15 | `skillnet-ai/src/skillnet_ai/evaluator.py:175-247`<br>`skillnet-ai/src/skillnet_ai/evaluator.py:333-367`<br>真的运行被评 skill 的脚本，解析 usage 行、识别占位符与缺失输入、带超时并分类结果，是少见的动态评估实现 | -3 评估对象是 skill 包，不做任意仓库的源码审查；-2 代码理解靠 LLM 读文件，无结构化符号解析 | medium |
| D4 证据可靠性 | 9/15 | E2 | 9/15 | `skillnet-ai/src/skillnet_ai/evaluator.py:794-804`<br>`skills/skillnet/SKILL.md:120-123`<br>注入围栏（随机 nonce + 转义）与四态证据区分属同类最佳；但评估结论无 file:line 追溯 | -4 五维评分为 LLM 判断，无逐条证据定位；-2 无覆盖率指标 | medium |
| D5 实际执行与验证能力 | 6/15 | E2 | 6/15 | `facts.tests.count=5`<br>`skills/skillnet/SKILL.md:40-45`<br>有 5 个测试文件与 CLI 入口，但未安装未运行，'可运行'仍属文档声称 | -6 未安装验证，入口可用性未经实测；-3 测试存在不等于通过，未执行 | medium |
| D6 持续迭代能力 | 8/10 | E2 | 8/10 | `facts.commit_date=2026-11-02`<br>`facts.repo_meta.stars=1475`<br>1475 star、距审查日 1 个月内有提交、有论文与多平台适配，维护活跃 | -2 无 release 记录，版本长期停在 0.1.x | medium |
| D7 WorkBuddy 适配性 | 6/10 | E2 | 6/10 | `skills/skillnet/SKILL.md:11-12`<br>`skillnet-ai/src/skillnet_ai/searcher.py:62`<br>有 SKILL.md、MIT、Windows 可装；但需 pip 安装 + 托管搜索端点 + 模型 Key，frontmatter 含非标准字段 | -2 检索依赖托管端点，离线不可用；-2 评估需模型 API Key | medium |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `skillnet-ai/src/skillnet_ai/evaluator.py:794-804`<br>`facts.risk.hits=5`<br>MIT、有注入防御与相关测试；但会执行第三方脚本、依赖 requests 与托管服务 | -1 评估阶段实际执行被评 skill 的脚本，需要沙箱约束 | medium |

> 备注：未安装 skillnet-ai，全部结论止于 E2；注入围栏设计已借鉴进本项目

### lingzhi227/agent-research-skills — 原始分 52 / 归一化 52（`9e6c085d65`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 10/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 9/15 | E2 | 9/15 | `skills/github-research/SKILL.md:26-35`<br>`skills/github-research/SKILL.md:88-185`<br>六阶段自动推进、每阶段检查点、断点可恢复；但发现链路依赖外部 gh，相关性打分需人工/模型填 | -3 发现阶段依赖已认证 gh CLI，本机不可用；-3 relevance_score 需逐个手工/LLM 标注，未自动化 | medium |
| D3 源码审查能力 | 8/15 | E2 | 8/15 | `skills/github-research/SKILL.md:288-301`<br>`skills/github-research/scripts/analyze_repo_structure.py:1-60`<br>结构/依赖/实现检索三件套，能定位到文件与函数；但实现检索是正则匹配，无语义理解 | -4 find_implementations 为正则/字符串匹配，易漏语义等价实现；-3 脚本只做结构统计，能力判断仍靠 agent 逐文件读 | medium |
| D4 证据可靠性 | 9/15 | E2 | 9/15 | `skills/github-research/SKILL.md:305-317`<br>`skills/github-research/SKILL.md:337-345`<br>强制读源码、technique_map 要求 repo+file+function、分阶段落盘；但无证据等级与覆盖率 | -4 无 E0–E3 分级，文档声称与代码确认混用；-2 无覆盖率与未验证清单字段 | medium |
| D5 实际执行与验证能力 | 7/15 | E3 | 7/15 | `verification: analyze_repo_structure exit=0`<br>`skills/github-research/SKILL.md:402-408`<br>脚本实测可跑并产出结构 JSON，错误处理有降级；但无测试、主搜索链未验证 | -5 无 tests 目录、无 CI；-3 主搜索脚本依赖 gh，未运行 | high |
| D6 持续迭代能力 | 3/10 | E2 | 3/10 | `facts.commit_date=2026-02-27`<br>`facts.repo_meta.stars=491`<br>2026-02-20 建仓、2026-02-27 后无提交，已 281 天；491 star 但无 release | -5 281 天无提交、无 release；-2 无可见的 issue/PR 响应记录 | medium |
| D7 WorkBuddy 适配性 | 3/10 | E2 | 3/10 | `skills/github-research/SKILL.md:398`<br>`facts.license=none`<br>`skills/github-research/SKILL.md:22-23`<br>Claude Code 专用安装路径、依赖 gh、无 License；无 Windows/WorkBuddy 适配说明 | -3 无 License，代码不可复用；-2 依赖已认证 gh CLI；-2 安装到 ~/.claude/skills，未适配其他宿主 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `skills/github-research/SKILL.md:402-408`<br>`facts.risk.hits=7`<br>错误处理完备、脚本纯标准库；但无 License、install.sh 未审、文档含 sudo 安装步骤 | -1 install.sh 未审，会写入 ~/.claude；-1 无 License 带来的合规不确定性 | medium |

> 备注：20 个 skill 中只审了 github-research；结论不可外推到整仓

### SkillAudit/skillaudit — 原始分 43.33 / 归一化 43.3（`349eff1e12`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 3.33/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 7/15 | E2 | 7/15 | `README.md:88-100`<br>`skills_eval/readme.md:7-19`<br>四阶段自动流水线、产物落盘、断点续跑；但执行依赖容器与双 Key，端到端无法自主完成 | -5 执行链依赖 Docker 与双 API Key，本机无法闭环；-3 阶段间需手工触发命令 | medium |
| D3 源码审查能力 | 9/15 | E2 | 9/15 | `README.md:7-12`<br>`skills_eval/task_judge/judge_logic.py:352-366`<br>静态扫描 + 生成探针 + 轨迹捕获 + LLM 判分，实现深度高；对象是 skill 包而非仓库 | -4 不提供仓库检索与跨仓比较；-2 最终判定由 LLM 给出，非确定性 | medium |
| D4 证据可靠性 | 11/15 | E2 | 11/15 | `skills_eval/task_judge/judge_logic.py:380-398`<br>四分类 trigger_verdict + exploitability 置信度 + 轨迹证据引用，明确处理'路径存在未触发'与误报 | -2 无统一证据等级定义；-2 无覆盖率统计 | medium |
| D5 实际执行与验证能力 | 3/15 | E2 | 3/15 | `README.md:60-82`<br>`facts.tests.present=false`<br>有 CLI 入口与 smoke 脚本，但需 Docker/Key，本机未运行；无 tests 目录 | -8 核心执行链未运行（无 Docker daemon）；-4 无测试目录，只有 smoke_*.py | medium |
| D6 持续迭代能力 | 5/10 | E2 | 5/10 | `facts.commit_date=2026-07-31`<br>`facts.repo_meta.stars=9`<br>有论文、Zenodo 数据集、Apache-2.0 规范发布；但 9 star、127 天未提交 | -3 127 天无提交；-2 9 star，社区采用度低 | medium |
| D7 WorkBuddy 适配性 | 2/10 | E2 | 2/10 | `README.md:78-82`<br>`facts.entry_points`<br>无 SKILL.md 入口，需 Docker + Anthropic/OpenAI Key + 私有 harbor fork，接入成本高 | -4 无 agent 入口；-4 需 Docker 与付费 Key，直接违反环境约束 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `facts.risk.hits=21`<br>`README.md:1-5`<br>Apache-2.0 + NOTICE、有明确的数据集许可区分；但 bootstrap 走远程脚本、依赖私有 fork | -1 bootstrap.sh 远程脚本安装；-1 依赖 git+https 固定 commit 的 harbor fork，供应链需审 | medium |

> 备注：论文级评估框架，环境门槛（Docker+双 Key）使其在本机不可用；双轴与 verdict 分类值得借鉴

### py-sit/github-search-skill — 原始分 42.17 / 归一化 42.2（`775b834142`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 9.17/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 5/15 | E2 | 5/15 | `SKILL.md:46-62`<br>定义了搜索→筛选→比较→克隆→复用计划的完整流程，但流程是给 agent 的文字指令，无编排、重试、空结果处理代码 | -6 无执行编排，全靠调用方 agent 逐步执行；-4 无空结果/失败分支处理 | medium |
| D3 源码审查能力 | 4/15 | E2 | 4/15 | `scripts/collect_repo_metadata.py:124-197`<br>`SKILL.md:57-60`<br>唯一实现是元数据采集与 README 预览，不做代码阅读或能力判定 | -8 无源码阅读能力，只有元数据与 README 前 40 行；-3 无 claim 级裁决机制 | medium |
| D4 证据可靠性 | 7/15 | E2 | 7/15 | `references/evaluation-checklist.md:14-37`<br>`SKILL.md:84-85`<br>要求绝对日期、禁止 recent/active 这类模糊词、要求文件归属；但无证据分级、无行号引用、无覆盖率 | -4 不区分文档声称与源码确认；-4 无 file:line 引用规范 | medium |
| D5 实际执行与验证能力 | 6/15 | E3 | 6/15 | `scripts/collect_repo_metadata.py:200-241`<br>`verification: exit=0`<br>有可执行脚本并实测通过（exit=0，输出 repos/errors/used_gh）；无测试、无 CI | -5 无任何测试文件；-4 脚本只覆盖元数据，未覆盖检索与比较 | high |
| D6 持续迭代能力 | 2/10 | E2 | 2/10 | `facts.commit_date=2026-03-20`<br>`facts.repo_meta.stars=10`<br>2026-03-17 建仓，2026-03-20 后无提交，审查日已 260 天；无 release | -5 260 天无提交、无 tag/release；-3 10 star / 0 fork，无外部采用信号 | medium |
| D7 WorkBuddy 适配性 | 5/10 | E2 | 5/10 | `SKILL.md:59`<br>`facts.license=none`<br>`SKILL.md:1-4`<br>有 SKILL.md、脚本纯标准库可在 Windows 跑；但无 License、硬编码作者本机路径、检索依赖外部 MCP | -2 无 License，代码默认不可复用；-2 硬编码 /Users/yrpy/Desktop 路径；-1 检索依赖外部 GitHub MCP，未自带 | medium |
| D8 安全性与维护性 | 4/5 | E2 | 4/5 | `facts.risk.hits=1`<br>`SKILL.md:59`<br>无危险执行路径，唯一命中是解码 README 的 base64；但无 License、克隆脚本未审 | -1 clone_or_update_repos.sh 未逐行审，含本机路径写入 | medium |

> 备注：唯一实测跑通的是元数据脚本；检索/比较/克隆流程均为文档指令

### huggingface/upskill — 原始分 40.83 / 归一化 40.8（`eec8ab46f9`）

| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |
|---|---|---|---|---|---|---|
| D1 需求匹配度 | — | — | 0.83/15 | criteria_hits 命中率 | — | — |
| D2 自主调研能力 | 5/15 | E2 | 5/15 | `README.md:23-43`<br>generate/eval/runs 三段自动化；但每步依赖模型 provider 与 HF Jobs，无法本地闭环 | -6 依赖 HF Jobs 与托管模型，离线不可用；-4 不覆盖仓库调研流程 | medium |
| D3 源码审查能力 | 8/15 | E2 | 8/15 | `src/upskill/evaluate.py:195-239`<br>`README.md:51-78`<br>12k LOC、有执行后端、验证器与 CI 质量门，工程完整；但只针对 skill 效果 | -5 无仓库/源码审查能力；-2 核心是模型调用编排，非静态分析 | medium |
| D4 证据可靠性 | 7/15 | E2 | 7/15 | `src/upskill/evaluate.py:233-239`<br>with-skill 与 baseline 对照，方法学正确，产物落盘；但无证据分级与引用机制 | -5 无证据等级/覆盖率；-3 结果依赖模型采样，未给置信区间 | medium |
| D5 实际执行与验证能力 | 6/15 | E2 | 6/15 | `README.md:51-78`<br>`facts.tests.count=16`<br>16 个测试文件 + format/lint/typecheck 脚本；依赖未安装，未运行 | -6 未安装未运行；-3 测试存在不等于通过 | medium |
| D6 持续迭代能力 | 7/10 | E2 | 7/10 | `facts.commit_date=2026-10-14`<br>`facts.repo_meta.stars=773`<br>773 star、审查前 52 天有提交、CI 规范完善 | -3 52 天无提交，无 release 说明 | medium |
| D7 WorkBuddy 适配性 | 4/10 | E2 | 4/10 | `README.md:15-21`<br>`facts.entry_points`<br>Apache-2.0、pip 可装；但需 uv + HF_TOKEN + 模型费用，且无 agent 入口 | -3 无 SKILL.md 入口；-3 强制托管模型/Jobs，成本与可用性风险 | medium |
| D8 安全性与维护性 | 3/5 | E2 | 3/5 | `src/upskill/verifiers.py:141`<br>`facts.risk.hits=3`<br>Apache-2.0；但 shell=True 与 eval 命中未深入处置 | -2 verifiers 使用 shell=True，输入边界未审 | medium |

> 备注：定位是 skill 生成/模型评测，与本需求交集很小；仅 baseline 对照方法可借鉴

## 3. 覆盖率

| 仓库 | 证据覆盖率 | 关键文件命中率 | 入口脚本执行率 | 未验证事项数 | 入口脚本 | 成功执行(含非入口) |
|---|---|---|---|---|---|---|
| NVIDIA/SkillEvaluator | 100% (7/7) | 8% (1/12) | 0% (0/7) | 3 | 7 | 0 |
| zjunlp/SkillNet | 86% (6/7) | 22% (2/9) | 0% (0/1) | 3 | 1 | 0 |
| lingzhi227/agent-research-skills | 100% (7/7) | 0% (0/7) | 0% (0/1) | 3 | 1 | 1 |
| SkillAudit/skillaudit | 83% (5/6) | 8% (1/12) | 0% (0/7) | 3 | 7 | 0 |
| py-sit/github-search-skill | 86% (6/7) | 50% (2/4) | 50% (1/2) | 2 | 2 | 1 |
| huggingface/upskill | 67% (4/6) | 8% (1/12) | 0% (0/7) | 2 | 7 | 0 |

> 覆盖率衡量“我们知道多少”，不衡量“它有多好”。覆盖率低的高分必须视为低置信结论。
> 关键文件命中率 = 已读文件 ∩ facts.key_files / key_files；入口脚本执行率按命令中的脚本名与实际入口匹配，非入口脚本的成功执行只计入末列。
