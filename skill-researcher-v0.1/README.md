# Skill Researcher V0.1

> 一个**可执行的**开源方案调研 Skill：按需求去 GitHub 找候选、浅克隆读源码、按统一口径评分、给出「直接使用 / 组合 / 改造 / 淘汰」的结论，并把证据和决策留痕。
>
> 本目录 = 可安装的 Skill 包 + 一次完整真实调研的全部证据。版本 V0.1，2026-12-05。

## 它解决什么问题

不是"帮你搜几个仓库"，而是**在没有可信评测的情况下做技术选型**。所以它有三条不可让步的设计：

1. **README 不是证据**，只有源码和运行结果才是。每条结论必须带 `文件:行号`。
2. **证据分级 E0–E3，分数受证据封顶**：没读代码最多 20%，没跑过最多 90%。写过多少文档都换不来分。
3. **判断与事实分离，脚本管算术**：事实由 `audit_repo.py` 采集，判断由人写进 `review.json`，`score.py` 合并并**校验证据路径真实存在**——本轮它真的拦下过编造 SHA 和引用未读文件。

## 目录结构

```
skill-researcher-v0.1/
├── README.md              本文件
├── 交付说明.md             目录树、已实现/未实现清单、已知问题、升级建议、怎么用
├── 测试记录.md             端到端测试：7 项验收逐条结论 + 可复现命令
├── skill-researcher/      ← 可直接安装的 Skill 包（23 个文件，目录名即 skill name）
│   ├── SKILL.md           主控：6 阶段工作流、证据分级、硬性禁止
│   ├── modules/           6 个阶段的方法论
│   ├── references/        评分口径、审查清单、平台兼容性
│   ├── templates/         5 份产物模板（含 11 节报告骨架）
│   ├── scripts/           gh_search / audit_repo / score / validate_package（纯标准库）
│   ├── tests/             3 条硬约束回归测试
│   └── database/          三个空 JSONL 模板
└── evidence/              ← 一次真实调研的完整证据链
    ├── 00-需求分析.md      真实问题 → 8 条可判定 criteria（M1–M5 权重 3，S1–S3 权重 1）
    ├── 01-候选发现.md      4 组查询策略、50 个候选的漏斗、召回缺口
    ├── 01-候选数据.jsonl   50 条候选（stars / license / pushed_at / 来源 query）
    ├── 01-搜索日志.json    查询原文、时间、命中数、取用数
    ├── 02-源码审查.md      6 个仓库的宣传 vs 实现差距、可复用设计、风险
    ├── 03-统一评分.md      8 维评分逐项依据（脚本生成）
    ├── 03-排名分档.md      归一化排名 + A/B/C/D 建议 + 置信度软肋（脚本生成）
    ├── 04-推荐结论.md      A/B/C/D 分档与六个必答问题
    ├── 05-反馈记录.md      本轮 6 处口径修正 + 下一轮 backlog
    ├── audit/              6 个仓库的 facts（客观事实）+ review（逐条裁决）
    ├── scores/             6 份评分文件（每维 raw / 等级 / 证据 / 扣分）
    └── db/                 candidates / decisions / feedback 三个积累库
```

## 这次样例调研的结论

测试需求：为 WorkBuddy 构建一个能调研 GitHub 开源方案、读源码核实、统一评分并给出选型建议的 Skill。
产出：50 个候选 → 6 个深审 → 42 个评分维度中仅 2 处达 E3（实机执行）：

| 项目 | 归一化 | D1 需求匹配 | 分档 | 判定要点 |
|---|---|---|---|---|
| NVIDIA/SkillEvaluator | 64.2 | 4.2/15 | D | 工程纪律最好（INCOMPLETE≠PASS），但评估对象是 skill 包 |
| zjunlp/SkillNet | 59.7 | 6.7/15 | D | 有真执行器 + 提示词注入隔离，但检索走托管端点 |
| lingzhi227/agent-research-skills | 52.0 | 10.0/15 | **C** | 唯一改造候选：骨架同构，但评分用 log(stars)、强依赖 gh、无 LICENSE |
| SkillAudit/skillaudit | 43.3 | 3.3/15 | D | 需 Docker + 双 Key + 私有 fork |
| py-sit/github-search-skill | 42.2 | 9.2/15 | D | 方向最准但太薄，且硬编码作者本机路径 |
| huggingface/upskill | 40.8 | 0.8/15 | D | 做的是生成 skill，不是调研选型 |

**结论：没有可直接用的方案（A 档要求 D1≥12，最高只有 10.0）；最优解是改造或自建这个薄壳。**

## 与仓库既有文档的关系

仓库根目录的 `00`–`11` 号文档是**方法论与知识体系**（调研体系设计、评价指标、提示词、一致性审计等）。本目录是它们的**可执行实现 + 一次真实验证**：

- 方法论 → `skill-researcher/modules/` 与 `skill-researcher/references/`；
- 指标 → `skill-researcher/references/scoring-rubric.md` 的 8 维 100 分制与证据封顶；
- 验证 → `evidence/` 里 6 个仓库的逐条裁决，能看出哪些口径在真实数据上站得住。

## 快速开始

```powershell
# 安装：把 skill-researcher/ 整个目录复制到 WorkBuddy 的用户 skill 目录
#   <workbuddy>/.user_skills/skill-researcher/

# 1) 在目标项目下建工作区
$proj = "C:\path\to\your-project"
New-Item -ItemType Directory -Force "$proj\Skill-Research\db","$proj\Skill-Research\runs" | Out-Null
Copy-Item "skill-researcher\database\*.jsonl" "$proj\Skill-Research\db\"

# 2) 多角度检索
python skill-researcher\scripts\gh_search.py --query "skill evaluation in:name,description stars:>=50" `
  --query "topic:agent-skill stars:>=50" --out "$proj\Skill-Research\runs\2026-12-06-x\01_candidates.jsonl"

# 3) 采集事实 → 写 review/scores → 评分
python skill-researcher\scripts\audit_repo.py --repo owner/name --out-dir "<run>\02_audit"
python skill-researcher\scripts\score.py --run-dir "<run>"
```

`score.py` 退出码非 0 表示存在硬错误（证据路径不存在、扣分不自洽、缺维度）——**改数据，不要改脚本迁就结论**。

自检：

```powershell
python skill-researcher\scripts\validate_package.py skill-researcher   # 18 项
python -m unittest discover -s skill-researcher\tests                 # 3 条硬约束回归
```

## 已知限制（别当成有）

- **召回弱于审查**：关键词搜不到小星数、名字不含能力词的项目（本次 4 个已知目标全靠种子渠道）。
- **D2–D8 仍是主观分**：只有 D1 由脚本机械计算；每分必附扣分理由，但没有消除偏差。
- **4/6 仓库只到 E2**："能装能跑"属推断，已在 `evidence/audit/*.review.json` 的 `unverified` 里列明。
- **单轮深审上限约 6–8 个**：再多上下文会紧张，需要分批。
- 未测：有 token 的高配额检索、MCP 生态、非 Python 项目。

详细清单见 `交付说明.md` §5–§7。

## 版本

| 版本 | 日期 | 变更 |
|---|---|---|
| V0.1 | 2026-12-05 | 首版：6 阶段工作流 + 4 个脚本 + 3 条回归测试 + 一次完整样例调研 |
