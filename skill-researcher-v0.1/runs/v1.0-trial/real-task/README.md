# V1.0 Trial 真实小任务

- 主题：本机 Python 静态检查 CLI（未使用 import / 未定义名称）
- 目的：只验证 Skill Researcher 的基本使用链路，不开展新的 Benchmark。
- 模式：轻量（默认）
- 日期：2026-12-06

## 产物

| 文件 | 内容 |
|---|---|
| `00_requirement.md` | 需求、MUST/SHOULD/MUST-NOT、验收信号 |
| `01_candidates.md` | 22 个候选、4 组搜索、筛选理由 |
| `01_candidates.jsonl` | 原始候选记录（含 `discovery_source`） |
| `search_log.json` | 查询、命中数、扩展开关 |
| `02_source_audit.md` | 3 个仓库的源码审查与 E3 记录 |
| `02_audit/*.facts.json` | `audit_repo.py` 生成的事实 |
| `02_audit/*.review.json` | 主张台账、文件读取、验证记录 |
| `scores/*.json` | 维度原始分/等级/证据 |
| `03_evaluation.md` | `score.py` 生成的统一评分表 |
| `03_ranking.md` | `score.py` 生成的排名/分档 |
| `04_recommendation.md` | A/B/C/D 建议与最小落地路径 |
| `05_feedback.md` | 反馈、发现的问题与迭代建议 |
| `evidence/source/` | 被引用源文件的 commit 快照 |
| `evidence/raw/` | E3 原始输出、退出码、样例 |

## 实际结果

- 搜索：22 个候选（≤30），未触发一跳扩展。
- 深审：3 个（pyflakes、flake8、autoflake）；ruff 因约 153 万行不进入轻量深审。
- E3：只有 pyflakes 执行了最小样例，退出码 1，检出 2 个未使用 import 和 1 个未定义名称。
- 评分：pyflakes A（84.5）、flake8 A（79.0）、autoflake C（70.4）。
- 注意：flake8 的 A 是评分脚本的单仓结构建议；它没有运行记录。报告层建议在 A 旁标注“待本机安装验证”。

## 复现

见 `../validation/commands.txt`。`score.py` 不修改分数迁就结论；行号越界会直接失败。

`02_audit/*.facts.json` 的 `local_path` 指向本机 `evidence/source/<repo>` 快照；如果整个仓库移动到另一个绝对路径，需要在 facts 中同步该字段或重新运行 `audit_repo.py`，否则 `score.py` 会按 fail-closed 拒绝。源码快照只含被引用文件，不是完整 clone。
