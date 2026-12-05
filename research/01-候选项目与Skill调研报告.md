# 01 · 候选项目与 Skill 调研报告

> 本文件是 `research/` 系列的第 2 份。阅读顺序见 `00-索引与证据分级.md`。
> **v0.2（2026-12-05）**：补充"第一批候选"覆盖声明与逐项检查深度；规模数据统一标注"页面显示/自报"；结论补决策状态。
> 所有结论标注证据级别：【实测】本轮真实访问/读取；【读码】读到具体文件内容；【文献】只看到论文/第三方文章；【推断】由以上推导，未验证。

---

## 0. 方法与覆盖声明

> 本文件是**第一批候选**的调研记录，不是"全网全面调研完成"。
> 11 个候选里，5 个指定项目做了定向阅读（1 个深读、4 个中读），6 个背景项目只做机制对照。覆盖缺口见 §0.4，后续方向见 §0.5。

### 0.1 发现渠道：实际用过 vs 只做过设计

| 渠道 | 是否实际使用 | 用法 | 覆盖结果 |
|---|---|---|---|
| GitHub 仓库页 / 目录树 | 是 | 逐个打开候选仓库 | 5 个指定项目 + 2 组 fork 关系 |
| `raw.githubusercontent.com` 原文 | 是 | 读 SKILL.md / README / 脚本 / 模板 | DeerFlow 3 个文件、Kalaris 1 个 SKILL、AREX/AAS/awesome 的 README |
| 通用搜索引擎 | 是 | 关键词 + 引用回溯 | 补入 6 个背景项目、DeepResearch Bench |
| 官方文档站 | 是 | WorkBuddy 技能规范、DeepResearch Bench 主页 | 宿主能力边界、评测维度 |
| 论文 / PDF | 是 | arXiv / ICLR / OpenReview 的摘要与片段 | AREX 论文、DeepResearch Bench |
| 注册表 manifest（`skills_index.json` 等） | **否** | 只看到结构与字段说明，未实际拉取解析 | 只形成 W1 的设计建议 |
| WorkBuddy SkillHub / 技能市场检索 | **否** | 未登录、未检索 | 未验证市场内是否已有同类技能 |
| GitHub 代码搜索（`path:SKILL.md`） | **否** | 未调用 | 可能漏掉大量单文件 skill |
| GitHub commit / issue / PR 逐条 | **否** | 提交历史页被 robots 拒绝 | 只有页面计数，没有演化证据 |
| 项目 Issue / PR 内容 | 部分 | 只看计数，未读具体条目 | 无法判断维护响应质量 |

### 0.2 每个候选的检查深度

| 候选 | 读了什么 | 没读什么 | 深度 |
|---|---|---|---|
| DeerFlow `github-deep-research` | SKILL.md 全文、`github_api.py` 全文、`report_template.md` 全文、目录树 | commit 历史、issue/PR 内容、是否有测试 | 深 |
| Kalaris | `citation-verification/SKILL.md` 全文、README、目录结构 | 其余 279 个 SKILL、`verify_citations.py` 源码、benchmark 原始数据 | 中（单 skill 深，全库浅） |
| AREX | 中文 README 全文、论文摘要、目录结构 | 单个 skill 的 SKILL.md、`skills/README.md`、架构文档、CLI 源码 | 中（方法层深，资产层浅） |
| AAS Core | README 全文、目录与 manifest 说明 | 2,872 个 skill 内容、CLI 源码、apply 流程 | 中（治理层深，资产层浅） |
| awesome-skills | README 全文、安装参数说明 | 1,962 个 skill 内容、installer 源码 | 中（交互层深，资产层浅） |
| gpt-researcher / open_deep_research / dzhng / STORM / smolagents | 第三方文章、官方文档摘要 | 源码、commit、issue | 浅（仅机制对照） |
| DeepResearch Bench | 主页、论文摘要、OpenReview 摘要 | 完整论文、数据集、评测代码 | 浅 |

### 0.3 证据级别定义

| 级别 | 含义 | 允许用它做什么 |
|---|---|---|
| 【实测】 | 本轮真实请求并拿到内容（含 HTTP 成功、字节数） | 可作为"该文件存在且内容如此"的证据 |
| 【读码】 | 读到具体实现（函数、分支、错误处理） | 可判断机制如何工作 |
| 【文献】 | 论文/博客/第三方评测的陈述 | 只能作为"作者声称"，不能当已验证能力 |
| 【推断】 | 由以上推导 | 必须写明推导链，不能进决策的硬依据 |

> 纪律：README 的"280+ skills""+134%"一律记为【文献·自报】，不写成"实测有效"。

### 0.4 本批未覆盖的部分

1. **注册表类渠道**：skills.sh、`skills_index.json`、SkillHub 都只做到"知道它存在"，没有实际拉取/解析；所以"发现能力"目前是设计，不是已验证能力。
2. **GitHub 代码搜索**：没有按 `path:SKILL.md` 搜过，可能漏掉大量单文件 skill。
3. **commit / issue / PR 演化**：未读任何一条具体记录，无法判断"机制是迭代出来的，还是初版即如此"。
4. **许可证逐文件**：只看了仓库级 LICENSE，没有逐 skill 核对（AREX 明确要求逐 skill 看）。
5. **运行验证**：未安装、未执行、未复现 benchmark；"能否在 WorkBuddy 跑"全部没有实测。
6. **候选规模**：11 个只是第一批，不能用来估算全网分布，也不能说"已经找全"。

### 0.5 后续值得继续搜索的方向

| 方向 | 为什么值得 | 建议渠道 |
|---|---|---|
| 注册表 / 市场 | 当前最大的发现缺口 | `skills_index.json`、SkillHub、skills.sh |
| 单文件 skill 库 | 代码搜索能挖到未打榜的实现 | GitHub code search `path:SKILL.md` |
| 评测与基准 | 给"调研质量"找外部参照 | DeepResearch Bench、FACT、RACE 原始论文 |
| 多 Agent 编排 | 默认单编排，需要知道何时该升级 | LangGraph / AutoGen / CrewAI 的公开案例 |
| 记忆与续跑 | W9 刷新与断点续跑可借鉴 | 长周期 agent 的 state 设计 |

---

## 1. 第一批候选全景（11 个）

| # | 项目 | 类型 | 规模（页面/README 显示，未独立核验） | 许可（仅仓库级） | 最高证据级别 | 一句话结论 |
|---:|---|---|---|---|---|---|
| 1 | bytedance/deer-flow · `github-deep-research` | 单仓库深调研 Skill | 1 个 SKILL.md + 1 个 py 脚本 + 模板 | 仓库级（未逐文件核） | 【读码】 | 轮次化调研的**最小完整闭环**，可改造（宿主未验证） |
| 2 | KalarisLabs/research-agent-skills | 科研 Skill 库 | 280+ skills、45 commits、232★ | 多许可（仓库 `LICENSES/`） | 【读码】 | **验证状态分类学**最值得借 |
| 3 | VectorSpaceLab/AREX-Skill | 技能蒸馏 + 技能库 | 5,000+ skills / 1,000 repos、108 commits、360★ | Apache-2.0（单 skill 另有许可） | 【读码】+【文献】 | **"操作知识"四阶段蒸馏**最值得借 |
| 4 | Kelv-py/agentic-skills（AAS Core） | Skill 目录控制面 | 2,872 skills、3,386 commits、0★（fork） | MIT | 【读码】 | **目录/选择/应用三层分离**最值得借 |
| 5 | nwlynch/awesome-skills | Skill 库（fork） | 1,962 skills、2,256 commits、0★（fork） | MIT | 【读码】 | **bundles vs workflows** 的区分最值得借 |
| 6 | assafelovic/gpt-researcher | Deep Research 框架 | ★ 数未核 | Apache-2.0 | 【文献】 | 固定流水线，引用密度可作基线 |
| 7 | langchain-ai/open_deep_research | LangGraph 主管-子代理 | ★ 数未核 | MIT | 【文献】 | **上下文隔离**的标准做法 |
| 8 | dzhng/deep-research | 极简 TS 实现 | 500 行级 | MIT | 【文献】 | **广度/深度双旋钮**的最小参考 |
| 9 | stanford-oval/storm | 视角引导写作 | — | MIT | 【文献】 | **多视角提问**提升组织度 |
| 10 | HuggingFace smolagents `open_deep_research` | Code Agent | — | Apache-2.0 | 【文献】 | 用"写代码"替代工具编排 |
| 11 | DeepResearch Bench（评测基准） | 评测方法 | 100 任务 / 22 领域 | 开源 | 【文献】 | RACE / FACT 可作验收参照 |

> 说明：
> 1. 第 1–11 项合起来是**第一批 11 个候选**；其中第 1–5 项做了定向阅读，第 6–11 项只做机制对照（见 §0.2 的深度列）。
> 2. 表中 ★、commits、skills 数量均为仓库页面/README 显示值，**未独立核验**；fork 的版本号以各自 README 为准。
> 3. 许可列只核到仓库级 LICENSE，没有逐 skill 核对；AREX 明确"每个 skill 有自己的许可证"。

---

## 2. 逐项目分析

### 2.1 DeerFlow `github-deep-research`

**身份**：`https://github.com/bytedance/deer-flow/tree/main/skills/public/github-deep-research`，目录下只有 `SKILL.md`、`scripts/`、`assets/` 三项【实测】。仓库页显示 607 issues、387 PRs【实测】。

**检查深度**：SKILL.md、`github_api.py`、`report_template.md` 三个文件全文【读码】；未读 commit 历史、issue/PR 内容；未运行脚本。

**它解决什么问题**：让 Agent 对"任意 GitHub 仓库"产出一份有时间线、有指标、有架构图、有来源分级的调研报告，而不是一次搜索后凭印象写总结。

**机制（内部）**：

| 机制 | 具体做法 | 证据 |
|---|---|---|
| 四轮递进 | R1 GitHub API → R2 Discovery（3–5 次搜索）→ R3 Deep Investigation（5–10 次搜索 + fetch）→ R4 Deep Dive（commits/issues/PRs） | SKILL.md 的 `Research Workflow` / `Research Rounds` |
| 由宽到窄的查询 | 给出可直接套用的 query 模板：`{topic} overview` → `{topic} architecture`、`{topic} vs alternatives` → `{topic} issues`、`site:github.com` | SKILL.md `Query Strategy` |
| 来源分级 | 官方文档/仓库 > 技术博客 > 新闻 > 社区 > 社媒，明确"最低权重只用于情绪" | 同上 `Source Prioritization` |
| 置信度分层 | High 90%+ / Medium 70–89% / Low 50–69%，按来源质量而非"感觉" | `Confidence Scoring` |
| 结构化工件 | 9 段式报告模板（元信息、摘要、时间线、分析、指标、优劣势、来源、置信度、方法） | `assets/report_template.md` 全文 |
| 图文并存 | Mermaid gantt / flowchart / pie 三种图 | SKILL.md + 模板 |
| 行内引用 | 强制 `[citation:Title](URL)`，并给出正反例 | `Citation Examples` |
| 失败通道分离 | `github_api.py` 用 `raise GitHubAPIError` 而不是返回 `"[README not found]"` 字符串，理由写在注释里：否则"限流"和"文件不存在"在 stdout 上长得一样 | 脚本 `GitHubAPIError` docstring【读码】 |
| 截断显式化 | tree 输出超过 100 条、或 GitHub 标记 truncated 时，追加 `[Tree output limit...]` / `[GitHub truncated...]` | `format_tree()` |
| PR 与 Issue 分离 | `issues` 命令过滤 `pull_request` 字段，`prs` 单独取 | `get_issues()` |

**为什么这样设计**（推断，但有代码支撑）：把"调研"拆成"先拿结构化事实（API）→ 再补外部语境（搜索）→ 最后回到时间序列（commit/issue）"，目的是让报告里的每条硬信息都有可回查的出处；失败与截断都显式化，是为了防止"没读到"被写成"没有"。

**优势**：闭环完整、模板结构完整（可改造，未在本项目验证）、错误处理比多数同类项目认真；SKILL.md 正文克制，符合渐进披露（细节放 `assets/` 与脚本）。

**不足**（读码可得）：

1. 轮次固定：R2 3–5 次、R3 5–10 次是写死的，没有"够了就停"的判据；
2. 置信度是**作者自评**，没有可执行校验；
3. 没有来源去重与冲突登记；
4. 没有成本/时间预算；
5. 依赖 `web_search`，但未声明其接口契约；
6. 未见测试文件。

**对 WorkBuddy**：SKILL.md + Python 脚本的形态与 WorkBuddy 技能包结构"文档兼容"；但脚本要 `requests`、要出网、要 `GITHUB_TOKEN`，需要改调用层。**结论：ADAPT（保留四轮法与模板，重写工具层）；状态 `PENDING_HOST_TEST`。**

**能替代我们已有哪个环节**：可替代 `06` 的 P1"单项目深度调研"里"GitHub 项目"这一类的执行骨架；不能替代 `04` 的评分与 `03` 的 F 决策。

---

### 2.2 KalarisLabs `research-agent-skills`

**身份**：`https://github.com/KalarisLabs/research-agent-skills`，232★、23 forks、45 commits、55 issues、4 PRs【实测】。README 自报 280+ skills、每 skill 含 `SKILL.md` + references + tested scripts【文献·自报】。

**检查深度**：`citation-verification/SKILL.md` 全文【读码】；README 与目录结构；**未读**其余 279 个 SKILL、`verify_citations.py` 源码、benchmark 原始数据；未核 commit 历史。

**它解决什么问题**：把"科研方法"变成 Agent 可加载的操作手册，重点治三种病：编造引用、AI 味写作、期刊规则过时。

**机制（以 `citation-verification` 为例，SKILL.md 全文已读）**：

| 机制 | 具体做法 |
|---|---|
| 四条不可协商规则 | ① 绝不凭记忆写参考文献；② 只有"标识符能解析且标题/一作/年份三者一致"才算 verified；③ 验不了就标 `% UNVERIFIED` 并告知；④ 还要验证"论文是否真的支持这句话" |
| 状态分类学（9 态） | `verified` / `found-add-doi` / `mismatch` / `doi-not-found` / `uncertain` / `not-found` / `retracted` / `unverifiable` / `error`，每态对应一个动作 |
| 退出码语义 | `0` 全部通过或仅缺 DOI；`1` 需要人；`2` 输入错误 |
| 解析降级链 | Crossref → DataCite（数据集/软件/Zenodo）→ OpenAlex → arXiv |
| 撤回检测 | Crossref `updated-by`（Retraction Watch）+ OpenAlex `is_retracted` 双查 |
| 只做机械修复 | 只自动补 `found-add-doi` 的 DOI；`mismatch/uncertain/not-found` 必须人工确认 |
| 幂等标注 | `--annotate` 可重复运行，替换/移除旧标记，不改条目正文 |
| 边界清单 | 会议论文无 DOI、预印本 vs 正式版、书/章节、数据集/软件、非英文文献分别给处理方式 |

**为什么这样设计**：它把"引用是否可信"从布尔判断变成**状态机**——因为现实里"查不到"和"查到了但不是这篇"和"查到了但被撤稿"是完全不同的处置。这是本轮看到的最值得迁移的一个设计。

**不足**：

- 依赖 Crossref/OpenAlex 等外部 API，限流与网络失败被归到 `error`，但重试策略未在 SKILL.md 中给出；
- 标题/作者/年份匹配仍是启发式，SKILL.md 自己也承认 `uncertain` 要人工；
- README 的"4/4 编造引用全部拦截"是自报小样本【文献·自报】，未见第三方复现；
- 280+ skills 的质量方差未知，未逐个体检。

**对 WorkBuddy**：`citation-verification` 是纯 Python 标准库 + 出网，形态上最接近 WorkBuddy 技能（SKILL.md + 脚本，推断）；但"出网 + 学术 API"在企业网络下可能需要连接器或代理。**结论：ADAPT（需网络封装与离线降级，不能记 ADOPT）；状态 `PENDING_HOST_TEST`；网络不通时降级为"人工核验清单"。**

**能替代我们已有哪个环节**：可替代 `06` P1 的"引用核验"手工步骤与 `03` D.5 证据台账里"来源可解析"这一列的部分判断。

---

### 2.3 AREX-Skill（VectorSpaceLab）

**身份**：`https://github.com/VectorSpaceLab/AREX-Skill`，360★、30 forks、108 commits、Apache-2.0【实测】；论文 `arXiv:2609.02749`《Repo-To-Skill: Distilling GitHub Repositories Into AI4AI Skills》【文献】。

**检查深度**：中文 README 全文 + 论文摘要 + 目录结构【读码/文献】；**未读**单个 skill 的 SKILL.md、`skills/README.md`、架构文档、CLI 源码；未核 commit 历史。

**它解决什么问题**：Agent 缺的不是模型或 harness，而是**操作知识**——"这个方法什么时候适用、该跑什么命令、怎么验证、失败了怎么恢复"。论文把这三件事命名为 operational knowledge。

**机制（内部）**：

| 机制 | 具体做法 | 证据 |
|---|---|---|
| 四阶段蒸馏 | anchor（界定能力）→ grounding（只允许 admissible evidence）→ 构建 candidate skill graph → verify & refine | README + 论文摘要【读码/文献】 |
| 图的组织 | area（20 个）→ capability family（178 个）→ repository → workflow | README |
| 路由器 | 请求先被缩小到 area/family/repo，再加载具体分支，而不是把 5000 个 skill 全塞进上下文 | README `Router` |
| 技能单元 | `SKILL.md`（范围/路由/工作流/验证）+ `references/`（provenance）+ `scripts/`（诊断与检查） | README 目录示例 |
| 无验证不发布 | "admits no skill without verification"；construction record 保留支持证据、验证检查、未解缺口 | 论文摘要【文献】 |
| 刷新机制 | 上游变化时刷新 repo skill，更新 provenance、routing、catalog | README `Refreshing Repo Skills` |
| 许可证分层 | 仓库 Apache-2.0，但**每个 skill 自带许可证**，以 skill 内为准 | README 警告 |
| 效果声明 | 固定模型/harness/预算，MLE-bench +134.3%、PaperBench +34.4%、FrontierCS +9.2%、PassNet +14.0% | 论文与 README 表格【文献·作者自报】 |

**为什么这样设计**：它把"读仓库"从一次性总结变成**可复用的资产**：先用"适用条件 + 验证 + 恢复"把知识压成单元，再用图与路由器解决"5000 个单元怎么在有限上下文里被找到"。

**不足**：

- 领域偏 ML/AI4AI，迁移到"通用调研"需要换 anchor；
- 5,000+ skills 的维护成本极高，单 skill 许可证使合规复杂；
- benchmark 由作者团队执行，未见独立复现；
- CLI 依赖 Node ≥22 与模型 API key，企业环境落地有门槛。

**对 WorkBuddy**：**不安装整套 CLI**。取其"四阶段蒸馏 + 路由 + provenance + 刷新"四件事，压成我们自己的"机制卡"流程。**结论：ADAPT（借方法，不装系统）；状态 `PROPOSED`；整套 CLI `REJECT`。**

**能替代我们已有哪个环节**：可替代 `03` D.2"通用执行步骤"里"读源码"这一段的组织方式；把"读完写一段话"升级为"读完产出一张可复用的机制卡"。

---

### 2.4 AAS Core（Kelv-py/agentic-skills）

**身份**：fork 自 `sickn33/agentic-awesome-skills`，0★、3,386 commits、README 标注 V20.1.0【实测】。上游 sickn33 自报 43k★【文献·自报】。

**检查深度**：README 全文 + manifest 说明【读码】；**未读** 2,872 个 skill 内容、CLI 源码、apply 流程；未核 commit 历史。

**它解决什么问题**：2,872 个 skill 的**目录治理**——怎么让 Agent 自己检索、自己选、把选择结果固化成可审阅的 stack，而不是人肉翻 catalog。

**机制（内部）**：

| 机制 | 具体做法 |
|---|---|
| 三层分离 | 目录（catalog）→ 选择（agent-owned selection）→ 应用（apply，实验性） |
| 结构校验与语义判断分离 | `compose_stack` 只在内存里校验 ID 与结构；README 明确"结构有效不等于语义适配/兼容/安全" |
| 预览不可变 | `stack validate` 校验 manifest，`stack plan` 写不可变 preview 供人审 |
| 上限 | manifest 技术上限 128 个 skill |
| 不做排序 | README 原话："Core does not rank or recommend skills" |
| 清单标准 | `skills_index.json` + `schemas/skills-index.v1.schema.json`，供宿主只加载被请求的 SKILL.md |
| 信任边界 | 安装/回滚标为 experimental opt-in，不在受支持路径内 |

**为什么这样设计**：目录越大，越不能把"选择"和"执行"混在一起；把选择结果先固化成 manifest、再出 plan、再让人批准，是为了让"装了什么"可审计、可回滚。

**不足**：0★ fork，实际维护在上游；核心能力止步于"预览"，apply 仍是实验性；不含质量评分（这是它的定位，不是缺陷）。

**对 WorkBuddy**：**不装 CLI**。借"三层分离 + 结构校验 ≠ 语义适配 + 计划预览"三条原则，形态上与 WorkBuddy 的 Plan 模式、技能市场相近（推断，未实测）。**结论：ADAPT（借原则）；状态 `PROPOSED`；2,872 skill 目录 `REJECT`。**

---

### 2.5 awesome-skills（nwlynch）

**身份**：同为 `sickn33/agentic-awesome-skills` 的 fork，0★、2,256 commits、README 标 V14.5.0，自报 1,962 skills【实测/自报】。

**检查深度**：README 全文 + 安装参数说明【读码】；**未读** 1,962 个 skill 内容、installer 源码；未核 commit 历史。

**它解决什么问题**：把"装哪些 skill、按什么顺序用"讲清楚。

**机制（内部）**：

| 机制 | 具体做法 |
|---|---|
| 三种交付面分离 | plugin（装什么）/ bundle（哪些常一起用）/ workflow（按什么顺序跑） |
| 精确集合安装 | `--skills a,b` + `--dry-run`，未知或歧义 ID 直接失败（fail closed） |
| 元数据过滤 | `--risk safe,none`、`--category`、`--tags` 收窄安装面 |
| 版本锚定 | `--release` 固定到发布版，避免 main 漂移 |
| 可解释预览 | 先出 install/update/remove 计划，再执行 |

**为什么这样设计**：skill 数量一多，真正的风险不是"找不到"，而是"装太多导致上下文过载与误触发"；所以它把"最小可用面"作为默认。

**不足**：fork 版本落后于上游（V14.5 vs V20.1 vs 上游更高），**存在版本漂移**；catalog 质量不齐；"workflow"只是顺序建议，不是可执行编排。

**对 WorkBuddy**：借"精确集合 + 干跑 + 风险过滤 + bundles/workflows 区分"，用于我们的技能安装与启用策略。**结论：ADAPT（借交互模式）；状态 `PROPOSED`；1,962 skill `REJECT`。**

---

### 2.6–2.11 背景对照（只做机制对照，不做完整评估）

| 项目 | 机制要点 | 对我们的用法 | 证据 |
|---|---|---|---|
| gpt-researcher | 固定流水线：planner 写子问题 → 并行抓取 → 聚合成长报告；官方文档给出 RACE 0.512、引用 62.9 条、可验证引用 35.2 条（+89%） | 作为"引用密度"的参照基线，不作为选型依据 | 【文献·厂商自报】 |
| open_deep_research | LangGraph supervisor + 隔离子上下文的子代理，最后汇总 | 支撑"子代理上下文隔离"这一设计 | 【文献·第三方】 |
| dzhng/deep-research | 约 500 行 TS，breadth / depth 两个旋钮 | 支撑"轮次与广度要可调、要有停止条件" | 【文献·第三方】 |
| STORM | 先问多视角问题再写，第三方称组织度 +25pp | 支撑 W0 的"多视角定题" | 【文献·第三方】 |
| smolagents 版 | Code Agent 用写代码代替工具编排 | 作为"脚本型技能"的另一种形态参考 | 【文献】 |
| DeepResearch Bench | 100 个博士级任务 / 22 领域；RACE 四维（全面、深度、指令遵循、可读）+ FACT（引用准确性）；人机一致性 72.56% | 作为我们验收指标的参照，不直接套用分数 | 【文献】 |

---

## 3. 横向发现

### 3.1 六个反复出现的模式

1. **分层加载**：metadata → SKILL.md → references/scripts。Anthropic 官方规范（<500 行、引用一层深）与 WorkBuddy 的技能结构一致【文献+实测】。
2. **先结构、后语义**：本轮读到的几个成熟项目，都先把"能不能解析/能不能装"与"好不好"分开（AAS 最明确）。
3. **状态而非布尔**：Kalaris 的 9 态引用状态、DeerFlow 的三级置信度，都比"对/错"更能指导动作。
4. **失败显式化**：DeerFlow 的 `raise` 注释、AAS 的 fail-closed、Kalaris 的 `error` 态，都在防止"没读到"被当成"没有"。
5. **可审阅的计划**：AAS 的 plan preview、WorkBuddy 的 Plan 模式、awesome-skills 的 dry-run，本质是同一件事。
6. **可刷新**：AREX 把 refresh 写进流程；其余多数项目没有，这是普遍缺口。

### 3.2 三个反模式（我们明确不学）

| 反模式 | 表现 | 为什么不学 |
|---|---|---|
| 目录崇拜 | 用"skills 数量"当质量 | 5,000 与 2,872 都是自报，且 fork 版本互相漂移 |
| 功能清单式调研 | 只记"它支持 X/Y/Z" | 无法回答"为什么这样设计、能不能迁移" |
| 自报指标当结论 | 把 +134%、4/4 拦截写成事实 | 没有独立复现，只能记为"作者声称" |

### 3.3 一个关键空白

**在本轮第一批 11 个候选里，没有一个同时解决"发现 → 机制提取 → 采纳决策 → 在特定宿主里组装 → 刷新"这五件事。**（这是对 11 个样本的陈述，不是对全网的断言。）
DeerFlow 强在执行、AREX 强在蒸馏与库、Kalaris 强在验证、AAS 强在治理、awesome-skills 强在安装。这正好说明：我们的工作流应当是**编排层**，而不是再写一个"更强的单项"。

---

## 4. 未验证与未知清单

| # | 未验证项 | 影响 | 后续怎么补 |
|---:|---|---|---|
| 1 | DeerFlow 的 commit/issue 具体演化 | 无法判断四轮法是迭代出来的还是初版即如此 | 网络允许时补 `git log -- skills/public/github-deep-research` |
| 2 | AREX 的 5,000 skills 抽样质量 | 只能引用作者声明 | 抽 10 个 skill 按统一 rubric 打分 |
| 3 | Kalaris 的 benchmark 复现 | 引用核验效果仍是自报 | 用我方 20 条已知真假引用做小样本复测 |
| 4 | WorkBuddy 的脚本运行时（Python/Node 版本、出网策略） | 决定哪些脚本能直接跑 | 在 WorkBuddy 里做一次最小脚本冒烟 |
| 5 | 专家团的积分成本 | 决定多 Agent 是否默认开启 | 用一次 3 专家任务实测账单 |
| 6 | 各项目许可证的逐文件核对 | 直接影响能否分发 | 采用前逐 skill 读 license 字段 |

---

## 5. 一句话总结

值得借的不是"它们有多少 skill"，而是五件机制：**四轮递进（DeerFlow）、状态分类（Kalaris）、操作知识蒸馏（AREX）、目录与选择分离（AAS）、精确集合与干跑（awesome-skills）**。这五件正好能拼成一个我们缺的编排层。
