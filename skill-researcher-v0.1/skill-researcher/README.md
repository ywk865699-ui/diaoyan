# Skill Researcher

**版本：V1.0 Trial**（`1.0.0-trial`）  
**状态：可安装、可本地使用。已写入 WorkBuddy 用户 Skill 目录，并被 `workbuddy.db` 的 `local_skills` 表索引；WorkBuddy UI 内实际对话触发未验证。**

Skill Researcher 是一个证据型开源方案调研 Skill。它把“GitHub 上有没有现成方案 / 这几个项目选哪个 / 这个仓库靠不靠谱”变成一条可复核的流程：多角度搜索、少量源码审查、按证据等级评分，最后给出 A 直接使用 / B 组合使用 / C 改造使用 / D 淘汰的建议。

它优先解决“找到真正值得用的项目”，不追求搜索数量，也不把普通选型做成大型 Benchmark。

## 什么时候使用

适合：

- 用户要选型、要知道“有没有现成方案”、要比较多个 GitHub 仓库。
- 用户要判断某个仓库能不能直接用、需要改多少。
- 用户要在 Skill / Agent / Workflow / MCP / CLI / 科研工程工具中找参考实现。

不适合：

- 只问某个库的某个 API 怎么用。
- 只指定一个仓库，问它内部某段实现。
- 只是要一篇 README 摘要。
- 用户明确说“帮我写一个”，且不要开源方案。

## 安装

### WorkBuddy

WorkBuddy 的实际用户 Skill 目录是：

```text
~/.workbuddy/skills/skill-researcher/
```

安装时必须复制**整个目录**，不能只复制 `SKILL.md`：

```powershell
$src = "D:\path\to\skill-researcher"
$dst = Join-Path $HOME ".workbuddy\skills\skill-researcher"
if (Test-Path -LiteralPath $dst) {
    Copy-Item -LiteralPath $dst -Destination (Join-Path $HOME ".workbuddy\skills\skill-researcher.backup-$(Get-Date -Format yyyyMMdd-HHmmss)") -Recurse
}
Copy-Item -LiteralPath $src -Destination $dst -Recurse
```

安装后先检查：

```powershell
Test-Path (Join-Path $HOME ".workbuddy\skills\skill-researcher\SKILL.md")
Get-ChildItem (Join-Path $HOME ".workbuddy\skills\skill-researcher") -Directory
```

如果 WorkBuddy 正在运行，重启客户端或刷新 Skill 列表后再确认它出现在 Skill 管理器中。仅把文件复制到目录，不等于客户端 UI 已完成重新索引。

本次 V1.0 Trial 的实测安装记录（2026-12-06）：

- 目标目录：`C:\Users\yan27\.workbuddy\skills\skill-researcher\`
- 源文件 28 个 / 安装文件 28 个，SHA-256 比对 0 差异。
- `%USERPROFILE%\.workbuddy\workbuddy.db` 的 `local_skills` 表能查到 `override_key=skill-researcher`，路径指向 `...\skills\skill-researcher\SKILL.md`，`disabled=0`。
- **未做**：WorkBuddy UI 内发起一次真实对话来验证触发。索引存在不等于 UI 对话已验证。

### 其他 agent 环境

如果环境使用 `.user_skills` 而不是 `.workbuddy/skills`，把同一完整目录复制到对应根目录即可。不要把 `runs/`、Benchmark 报告或本项目仓库放进 Skill 目录。

## 首次自检

在 Skill 根目录执行：

```powershell
python scripts/validate_package.py .
python -m unittest discover -s tests -v
```

期望：

- 包自检全部通过（当前 18/18）。
- 23 条回归测试通过（证据路径/行号/角色/E3 + 搜索扩展）。

如果 Python 不在 PATH，使用当前环境可用的 `python` / `py` 解释器；脚本只依赖 Python 标准库。

## 使用方式

### 1. 建立工作区

不要在 Skill 安装目录里写调研产物。首次运行把 `database/*.jsonl` 复制到项目目录：

```text
Skill-Research/
├── db/{candidates,decisions,feedback}.jsonl
└── runs/2026-12-06-example/
    ├── 00_requirement.md
    ├── 01_candidates.md
    ├── 01_candidates.jsonl
    ├── 02_source_audit.md
    ├── 02_audit/*.facts.json
    ├── 02_audit/*.review.json
    ├── 03_evaluation.md
    ├── 03_ranking.md
    ├── scores/*.json
    ├── 04_recommendation.md
    └── 05_feedback.md
```

### 2. 需求分析

使用 `modules/requirement-analysis.md` 和 `templates/requirement-template.md`。把关键词翻译成：

- 真实问题；
- MUST（最多 5 条，每条可判定）；
- SHOULD；
- MUST-NOT；
- 运行环境和验收信号。

### 3. 搜索

默认轻量模式：

- 4–6 组不同角度查询；
- 候选池默认不超过 30；
- 只对 3–5 个短名单项目做源码审查；
- 一跳扩展最多额外 10 个候选。

用户明确说“全面 / 穷尽 / 深度尽调 / benchmark”时，才使用 15–60 个候选和 4–8 个深审项目。

```powershell
python scripts/gh_search.py `
  --query "python unused imports linter cli" `
  --query "pyflakes" `
  --query "flake8" `
  --query "ruff python linter" `
  --limit 8 --min-stars 10 `
  --out 01_candidates.jsonl
```

可选一跳扩展：

```powershell
python scripts/gh_search.py `
  --expand-from 01_candidates.jsonl `
  --out 01_candidates.jsonl `
  --expand-seeds 5 --expand-max 10
```

扩展候选不是结论，仍要回到原筛选、源码审查和评分流程。

### 4. 源码审查

```powershell
python scripts/audit_repo.py `
  --repo owner/name `
  --workdir "$env:TEMP\sr" `
  --out-dir 02_audit `
  --candidates 01_candidates.jsonl
```

只审短名单。默认每仓 15–25 分钟、4–8 个文件；至少读入口和 1 个核心实现。结论必须使用真实 `path:line`，不能用 README 代替源码。

### 5. 评分与决策

```powershell
python scripts/score.py --run-dir .
```

评分脚本会拒绝：

- 不存在的文件；
- 越界或反向行号；
- 路径穿越、绝对路径、空引用；
- README 冒充 E3；
- 测试源码冒充测试通过；
- 静态源码冒充运行验证；
- E3 缺少带 `exit` 和 `scope` 的运行记录。

评分通过后，按 `modules/decision-making.md` 给出 A/B/C/D；不能因为“项目看起来不错”跳过证据门槛。

### 6. 反馈

把用户采纳、否决、新约束、评分口径变化写入 `05_feedback.md` 并追加 `db/feedback.jsonl`。复用历史结论前必须复核仓库当前状态。

## 证据等级

| 等级 | 含义 | 最高可支撑 |
|---|---|---|
| E0 | 只有名称/描述 | 未核实 |
| E1 | README/文档声称 | 文档声明 |
| E2 | 源码确认 | 静态实现 |
| E3 | 本机/WorkBuddy/目标环境真实执行 | 运行验证 |

README 只能到 E1；测试源码只能到 E2，不能证明测试通过；E3 必须有运行记录、退出码和运行范围。

## 已知限制

- 没有 GitHub token 时，GitHub 代码搜索可能返回 401；当前一跳扩展只覆盖 README 链接、同组织相关仓库和可选 manifest，不覆盖 `used-by` 或完整反向依赖。
- 扩展候选是线索，不是质量结论；必须经过原有筛选、源码审查和评分。
- 默认只做轻量调研；没有 200 条真实参考文献、全量召回率或大型 Benchmark 结论。
- WorkBuddy 文件安装和 Skill 识别是两件事：复制完整目录后，仍应重启/刷新客户端确认 Skill 列表；如果客户端未刷新，不能声称“已验证识别”。
- `score.py` 对旧记录保留了 `facts.*` 机器事实引用兼容，但它不是文件行号证据；新记录优先写真实 `path:line`。
- 不修改 D1–D8 权重和 E0–E3 定义；不把历史 Benchmark 材料放进 Skill 安装目录。

## 测试与记录

最近一次包验证：2026-12-06。

- `python scripts/validate_package.py .`：18/18 passed，exit 0。
- `python -m unittest discover -s tests -v`：23 tests OK，exit 0。

完整原始输出和一次轻量真实任务记录在仓库的 `runs/v1.0-trial/`，不属于 Skill 安装目录，也不影响本 Skill 独立运行。

版本变化见 `CHANGELOG.md`。
