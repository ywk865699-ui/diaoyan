# 模块 2 · 候选发现

**产出**：`01_candidates.md` + `01_candidates.jsonl`
**目的**：在可解释的搜索范围内，把"可能有用"的仓库捞到可判断的规模，并把"明显没用"的当场剔掉。默认目标不是"不漏一切"，而是**在有限预算内找到值得深审的项目**；只有用户明确要求全面调研时，才扩大召回范围。

## 一、四组查询角度（每组至少一条）

只搜一种角度，结果必然偏。四组都跑：

| 角度 | 用来找 | 例句 |
|---|---|---|
| **能力词** | 直接解决同一问题的实现 | `"github repository research" agent`、`"code audit" llm`、`"skill evaluation"` |
| **制品类型** | 同形态的 Skill / Agent / MCP / CLI | `filename:SKILL.md repository research`、`topic:agent-skill`、`mcp server github search` |
| **生态聚合** | 别人已经整理过的清单（再顺着清单挖） | `awesome agent skills`、`awesome-llm-agents`、`claude code skills` |
| **代码级特征** | 靠命名搜不到、只能靠代码特征定位的 | `search/code` 搜 `SKILL.md` 里的特征短语、或搜特定 API 调用 |

补充两个便宜角度：
- **反向依赖**：找到 1 个相关项目后，看它的 fork / used-by / 相似仓库。当前脚本未自动实现 used-by，需人工查 GitHub 页面。
- **论文实现**：如果需求里有具体方法名，搜 `paper title + github` 或仓库 README 里的 arXiv 号。

### 1.0 搜索预算

- **轻量（默认）**：4–6 组查询，候选池 ≤ 30；合格候选足够后停止搜索，不做全量扫描。
- **全面**：用户明确要求"全面/穷尽/深度尽调/benchmark"时，4 组以上查询，候选 15–60；仍需记录未覆盖角度。
- 同一查询不要因为换了措辞就当成新角度；四组角度至少要覆盖能力词、制品类型、生态聚合中的三类，有代码入口时再补代码级特征。

### 1.1 一跳扩展（轻量、可选）

搜索得到有价值 seed 后，用同一条流程做一次一跳扩展，不要新建搜索系统：

```powershell
python scripts/gh_search.py `
  --expand-from 01_candidates.jsonl `
  --out 01_candidates.jsonl `
  --expand-seeds 5 --expand-max 10
```

扩展来源只允许三类：

1. seed README 中指向 GitHub 仓库的外部链接（记录 `README.md:行号`）；
2. seed 所属 GitHub 组织的相关仓库（按名称/描述/topic 与 seed 共享关键词过滤，避免把同组织无关仓库全量倒入）；
3. 可选：`pyproject.toml` / `package.json` / `requirements.txt` 中的 GitHub 链接（加 `--expand-manifests`）。

规则：

- 单轮最多额外增加 **10** 个候选；硬上限在脚本内执行，不靠人工计数。
- 每个候选写 `discovery_source`、`discovery_sources`、`discovered_from`、`discovery_evidence`；重复命中只补来源，不重复计数。
- 扩展结果只是候选，**不进入短名单、不自动评分**，仍走原有硬门槛、源码审查和 D1–D8。
- 扩展发现不了就写“无”，不要为了凑数保留无关仓库；如果 GitHub 无 token 导致 code search 401，明确记录限制，不要声称已做代码搜索。

## 二、查询语法速查（GitHub 仓库搜索）

```text
"exact phrase"           精确短语
in:name  in:description  in:readme   限定字段
stars:>50  forks:>10     数值门槛
pushed:>2025-06-01       最后推送时间（用绝对日期，别用"近期"）
created:>2024-01-01      创建时间
language:python          语言
topic:agent-skill        主题标签
license:mit              许可证
archived:false           排除归档
```

组合示例：`skill evaluation in:name,description stars:>5 pushed:>2025-06-01 -archived:true`

## 三、执行与配额

```powershell
python scripts/gh_search.py `
  --query "\"github repository research\" agent" `
  --query "filename:SKILL.md research" `
  --query "topic:agent-skill evaluation" `
  --query "awesome agent skills" `
  --limit 8 --min-stars 3 `
  --out 01_candidates.jsonl
```

- 无 token：搜索 10 次/分。脚本已在多查询间自动退避；**不要手工连发**。
- 有 token：30 次/分。仍要合并查询，别一个词一次。
- 每次查询记录：语句、时间、命中数、取用数。这些进 `01_candidates.md` 的"搜索日志"表。
- 配额耗尽就停：用已有候选继续，报告里写"配额耗尽时间 + 未覆盖角度"。

## 四、筛选：先硬门槛，再软打分

**硬门槛（命中即出局，写明理由）**

| 门槛 | 理由 |
|---|---|
| `archived: true` 且无后继项目 | 不再维护，风险不可控 |
| 仓库 404 / 空仓 / 只有 README | 无实现可审 |
| 明显错域（如要 PDF 解析却搜到 PDF 阅读器） | 与 MUST 无交集 |
| 纯商业产品仓库（只有下载链接与定价页） | 源码不可得，无法审查 |
| 明确排除项命中（如需求禁用某许可证） | 与需求冲突 |

**边界情况**：无 License 不直接淘汰（可能仍值得借鉴设计），但要在候选表标 `license: none`，并在评分时压 D7。

**辅助项目桶**：不满足主需求、但某个组件有借鉴价值的（例如只有一个很好的 HTML 报告模板），单独列一节"辅助参考"，不参与主排名。这是防止"要么全用要么全不用"的关键。

## 五、候选记录字段（`candidates.jsonl` 每行一条）

| 字段 | 说明 |
|---|---|
| `repo` | `owner/name` |
| `url` | 完整地址，必须有 |
| `type` | `skill` / `agent` / `workflow` / `mcp` / `framework` / `tool` / `benchmark` / `aux` |
| `positioning` | 一句话：它到底是干什么的（自己的话，不抄简介） |
| `core_features` | 2–4 条，来自 README 与目录结构 |
| `stack` | 语言 + 关键依赖 |
| `pushed_at` / `stars` / `license` / `archived` | 抓取到的原值；没抓到写 `null` 并注明 |
| `has_skill_entry` | 是否有 `SKILL.md` 或等价 agent 入口（`true/false/unknown`） |
| `match_prelim` | `high/medium/low`，初判，允许后续被推翻 |
| `open_questions` | 待验证问题，2–3 条，直接变成模块 3 的审查清单 |
| `query` / `fetched_at` | 来源与时间，保证可复现 |
| `discovery_source` / `discovery_sources` | 首次/全部发现来源；搜索写 `search:<query>`，扩展写 `readme_link:<seed>`、`org:<owner>` 或 `manifest:<file>:<seed>` |
| `discovered_from` / `discovery_evidence` | 扩展来源的 seed 与证据位置（如 `README.md:243`）；普通搜索为空 |

## 六、去重与配额分配

- 按 `repo` 小写去重；同仓多次命中时合并，`query` 保留数组。
- **默认轻量**：候选池 ≤ 30，短名单 **3–5 个**（能审完为准）；全面模式才用 15–60 个候选、4–8 个短名单。
- 选短名单时保证**类型多样**：至少包含 1 个"最像成品"的、1 个"最像库"的、1 个"生态清单/框架"。全选同一类，最后只能得到"都差不多"的结论；如果候选池不足，记录原因，不强行凑数。

## 七、检查点

- [ ] 四组角度都跑过，日志完整（语句+时间+命中数）
- [ ] 候选池不超过当前模式上限（默认 ≤ 30），去重后无重复
- [ ] 每个候选有 `open_questions`，且至少一条是"README 说了但我要去代码里确认的"
- [ ] 硬门槛淘汰项有理由
- [ ] 默认短名单 3–5 个，全面模式 4–8 个，类型不全相同
- [ ] 搜索不足候选数时写明原因，不把"搜不到"伪装成"没有"

## 八、常见错误

- **只搜名字带 skill 的**：大量能力藏在 `cli`、`framework`、`agent` 里。
- **一次查询就定名单**：单查询的召回率极低，且容易命中 SEO 仓库。
- **按 Star 排序只取头部**：头部常是"清单/教程"，真正的实现往往 100–2000 星。
- **把 awesome 清单当候选**：清单是**索引**，要顺着它去挖里面的具体项目。
- **不记时间**：一周后无法判断结论是否过期。
