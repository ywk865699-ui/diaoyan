# CLEANUP LOG · diaoyan

**执行日期**：2026-12-06
**执行基线**：`main` / `585c424432623b5473133b568556aa9acfa2f081`
**操作范围**：仅 `ywk865699-ui/diaoyan`；未操作 `ywk865699-ui/banjiandu`
**执行结果**：删除 5 个旧 `research/` 工作流文档；核心 Skill、`skill-researcher-v0.1` 的 scripts/tests/modules/references、Benchmark-01/02 均未删除或修改。

## 1. 实际删除文件

| 文件路径 | 原有用途 | 删除理由 | SHA-256（删除前） |
|---|---|---|---|
| `research/00-索引与证据分级.md` | 旧 W-Flow 索引、L1–L4 证据分级与系列边界说明 | 旧「智能体调研工作流」专项文档，已被 `skill-researcher-v0.1` 取代；无核心 Skill、脚本、测试依赖；原文保留在 Git 历史 `585c424` | `012a47c950c1fd09018dce4b65af94d12148b493d503bbabe3e9cd19f3b759a6` |
| `research/01-候选项目与Skill调研报告.md` | 旧 W-Flow 第一批 11 个候选项目/Skill 调研记录 | 旧专项调研记录，不属于 Benchmark-01/02 的保护证据；无核心代码/测试依赖；原文保留在 Git 历史 `585c424` | `a89b4e70df9d78ac3b7d0fd37a96e4fe6eab10ab3e80eef97ebf0db0f2718bf2` |
| `research/02-能力地图与采纳决策.md` | 旧 W-Flow 能力地图、15 条设计思想与 20 条决策 | 旧工作流设计产物，已被 V0.1 的评分与决策流程取代；无核心依赖；原文保留在 Git 历史 `585c424` | `cc6eee138a13a7797c9b163d0e4cb79a02f7f33c2cb0ba72104c16e99ddeb97f` |
| `research/03-专属调研工作流设计.md` | 旧 W-Flow 的 W0–W9 流程、数据结构与 MVP 形态 | 旧工作流设计文档，未被 `skill-researcher` 代码/测试引用；`migration-map.md` 保留历史迁移结论并已标注原文提交；原文保留在 Git 历史 `585c424` | `7889801a42012f0a938bd6de15c879ebf37da1f5b8f2927f3096f651c827ad82` |
| `research/04-实施与验证计划.md` | 旧 W-Flow 的实施、验证、预算与验收计划 | 未执行的旧计划文档，不属于 Benchmark-01/02 证据；无核心依赖；原文保留在 Git 历史 `585c424` | `4007f59ba52fc5f08a051388c155ac3cd155892c46503b4c0615315d46419bdf` |

## 2. 因依赖或证据价值保留的清单

| 文件/目录 | 保留原因 |
|---|---|
| `00-交付物索引.md` | 被 `skill-researcher-v0.1/README.md` 对根目录 `00–11` 的方法论说明、`07`/`09` 及 `audit/consistency-audit.ps1` 引用；删除会断链 |
| `07-给GPT的交接说明.md` | 被 `00`、`09`、`audit/consistency-audit.ps1` 引用；是旧体系交接入口 |
| `11-P8工作流质量验证方案.md` | 被 `00`、`06`、`07`、`08`、`09`、`audit/consistency-audit.ps1` 引用；属于未执行但仍有索引价值的方案 |
| 其余根目录 `01-06`、`08-10` | 属于根目录 v1.0 文档集，仍被 `00`/`07`/`09`/`audit` 引用；本次不扩大删除范围 |
| `audit/` 6 个文件 | 旧体系审计脚本、独立复核记录与历史日志；`audit/README.md` 明确要求保留两份日志，不能按重复文件删除 |
| `skill-researcher-v0.1/skill-researcher/SKILL.md`、`scripts/`、`tests/`、`modules/`、`references/` | 核心 Skill 及其脚本、测试、参考资料；绝对保护 |
| `skill-researcher-v0.1/runs/benchmark-01/`、`runs/benchmark-02/` | Valid Benchmark 证据与调研成果；绝对保护 |

## 3. 引用处理

- `skill-researcher-v0.1/migration-map.md` 增加清理说明：旧 `research/00–04` 已从工作树移除，原文可从 `585c424` 取回；表中的 `research/...` 仅作历史定位。
- `skill-researcher-v0.1/README.md` 未修改；其引用的根目录 `00–11` 均保留。
- `audit/` 未修改；其引用的根目录文档均保留。
- `research/` 目录本身不再保留文件（Git 不跟踪空目录）。

## 4. 删除前后数量

| 项目 | 清理前 | 清理后 |
|---|---:|---:|
| tracked 文件总数 | 387 | 383 |
| `research/` 文件数 | 5 | 0 |
| `skill-researcher-v0.1/` 文件数 | 363 | 363 |
| Benchmark-01 文件数 | 136 | 136 |
| Benchmark-02 文件数 | 72 | 72 |

> 清理后 tracked 总数包含本次新增的 `CLEANUP_LOG.md`；不含未跟踪文件。
