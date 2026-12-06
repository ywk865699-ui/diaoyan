# Benchmark-01 原始材料说明

本目录是 `runs/benchmark-01/` 的原始材料归档，用于第三方复核。文件按审计时的原样复制；除 `README.md`、`reproduce_clones.ps1`、`scripts/verify_raw.py`、`scripts/recompute_stats.py`、`validator_tests/*` 外，未改写内容。

## 1. 目录

| 路径 | 内容 | 数量 |
|---|---|---:|
| `search_raw/*.json` | GitHub Search API 原始响应（含 `total_count`、`incomplete_results`、`items`） | 38 |
| `search_log.jsonl` | 每条 query 的执行日志（qid、query、时间、total_count、returned、taken、status） | 38 |
| `candidate_raw.json` | `pool.py` 的完整输出：499 个 unique repo，含 `id`、`full_name`、`aliases`、`queries`、`fork`、`archived`、`status` | 499 |
| `clones.json` | 7 个深审仓库的克隆目录、固定 commit、commit date、体积 | 7 |
| `facts/*.facts.json` | `audit_repo.py --local` 生成的机器事实 | 7 |
| `review/*.review.json` | 深审 claim、files_read、verification | 7 |
| `scripts/*.py` | 搜索、候选池、克隆、facts 原始脚本，以及 `verify_raw.py`、`recompute_stats.py` 复算脚本 | 8 |
| `build/*.py` | 聚合、评审构建、候选分层脚本 | 5 |
| `validator_tests/*` | `score.py` 缺陷测试脚本、README 与合并结果 | 3 |
| `command_log.txt` | 人工整理的关键命令与输出（不是完整 shell transcript） | 1 |
| `tiers.json` | 499 条 S/A/B/C/D 分层快照 | 1 |
| `00_requirement.md` | D1 判定口径（搜索前定稿） | 1 |

`SHA256SUMS.txt` 是本目录所有归档文件的 SHA-256。

## 2. 三个统计口径

- `api_returned`：单条 query 的 `len(response.items)`；受 `per_page=30` 限制。
- `logged_taken`：`search*.py` 写入的 `min(len(items),20)`。它只是人工查看上限，**不是**进入候选池的条数；`pool.py` 实际遍历全部 `items`。
- `unique`：跨 38 条 query，按 GitHub repo `id` 去重后的仓库数。

因此 571 returned 与 410 taken 不矛盾：410 是 38 条 query 的 `min(returned,20)` 之和；候选池实际处理 571 条，去重后 499 个 repo。逐条复算见 `../搜索统计复算.json`。

## 3. 复现

### 3.1 克隆到固定 commit

```powershell
pwsh -File raw/reproduce_clones.ps1
```

脚本按 `clones.json` 的 7 个 SHA 逐个 `git init` → `git fetch --depth 1 origin <sha>` → `git checkout --detach FETCH_HEAD`，并断言 `rev-parse HEAD` 等于目标 SHA。输出目录为 `raw/clones/`。

原始 `scripts/clone_repos.py` 只做 `git clone --depth 1` 默认分支，然后记录 HEAD；它**不能**保证未来仍落在同一 commit。复现请用上面的脚本，不要直接重跑 `clone_repos.py` 后假定 commit 不变。

### 3.2 复算搜索统计

```bash
python raw/scripts/verify_raw.py --raw-dir raw --tiers ../tiers.json
```

脚本只读 `search_raw/*.json`、`search_log.jsonl`、`candidate_raw.json`、`tiers.json`，输出 returned / taken / processed / unique / candidate / tiers 的复算值，不调用网络。

### 3.3 复现校验器缺陷测试

```bash
python raw/validator_tests/run_tests.py --out raw/validator_tests/results.json --label current_environment
```

脚本动态导入 V0.1 `score.py`，不修改文件；在临时目录构造合成 facts/review/score，跑 `--no-db`，把 12 个用例写入 `validator_tests/results.json`。结果包含 `current_environment` 与 `cross_path_simulation` 两段，`third_party_machine_tested=false`；两段都含 `score_py_sha256`，可与 `../证据校验器缺陷报告.md` 的哈希对照。

### 3.4 重跑评分

```bash
python ../../skill-researcher/scripts/score.py --run-dir . --no-db
```

注意：`score.py` 会覆盖 `03_evaluation.md` / `03_ranking.md`；本轮修复没有覆盖旧版，而是把修正结果写到 `03_evaluation_修正.md` / `03_ranking_修正.md`。复跑前请先备份。

## 4. 未归档的材料与原因

| 材料 | 是否归档 | 原因 |
|---|---|---|
| 7 个仓库的完整 clone | 否 | 约 175 MB 第三方代码，含各自 License；体积与再分发成本高。已提供固定 SHA + 克隆脚本，可逐字节复现。 |
| 完整 PowerShell 命令历史 | 否 | 审计时只保留了人工整理的 `command_log.txt`；没有逐条 stdout/stderr 的 shell transcript。不能用事后补写冒充原始日志。 |
| GitHub API Token | 否 | 本轮使用未认证 Search API；脚本中没有 token。 |
| LLM 调用日志 | 否 | 本轮未调用被评项目的 LLM；只做静态源码审查。 |

## 5. 本地路径说明

`facts/*.facts.json` 的 `local_path` 是审计机上的 `D:\Temp\bench01\clones\...`。它只是环境元数据，**不是**第三方可复现证据；真正的证据是各 claim 的 repo-relative `path:line`。第三方复现时：

1. 用 `reproduce_clones.ps1` 克隆到 `raw/clones/`；
2. 将 `facts/*.facts.json` 的 `local_path` 改为本机 `raw/clones/<owner>__<repo>` 的绝对路径；
3. 再运行 `score.py`。`score.py` 对不存在的 `local_path` 会 fail-open（见 `../证据校验器缺陷报告.md`），所以不要用缺失路径来“通过”校验。

## 6. 数据边界

- `search_raw` 是 2026-12-06 的 GitHub 搜索结果快照；今天重跑同一 query 会得到不同结果。复算统计应以归档快照为准。
- `candidate_raw.json` 的 `stars`、`pushed_at` 等是快照值；`tiers.json` 的分层是元数据分诊，不是源码结论。
- 7 个深审项目的结论只覆盖归档的固定 commit；不能外推到默认分支的最新状态。
