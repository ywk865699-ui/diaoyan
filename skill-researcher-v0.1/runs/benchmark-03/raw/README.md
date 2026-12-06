# raw 证据索引

本目录只放 Benchmark-03 的原始搜索、运行和校验输出；不含 clone。

- `s1_keyword_baseline.jsonl` / `s1_keyword_baseline_log.json`：4 条精确短语查询的候选与 total/returned/taken。
- `s2_keyword_expansion.jsonl` / `s2_keyword_expansion_log.json`：4 条关键词扩展查询的 73 条候选与 4,729 条总命中。
- `sourcegraph_crossref_api.txt`、`sourcegraph_retractionwatch.txt`、`sourcegraph_openalex_api.txt`：Sourcegraph 公共 API 原始 SSE。
- `sourcegraph_summary.json`、`sourcegraph_queries.json`：代码搜索命中仓库统计与查询说明。
- `github_code_search_401.txt`：GitHub 无 token code search 的 401 响应。
- `candidate_pool_15.json`：15 个候选及来源/处置。
- `clones.lock`：深审仓库的 URL、commit、license；clone 未提交。
- `final_scores.json`：D1–D8 原始分、E2 封顶、最终分和判定。
- `evidence_excerpts.md`：关键源码/日志的最短摘录，每条含 path:line 与 commit。
- `paper_preflight_demo.json`、`paper_preflight_demo_exit.txt`：12 条 demo 的 JSON 报告与退出码。
- `paper_preflight_pytest.txt`、`paper_preflight_pytest_exit.txt`：1405 passed / 1 skipped。
- `citecheck_version.txt`、`citecheck_sample.json`、`citecheck_sample_exit.txt`、`citecheck_mcp_probe.txt`：CLI 版本、4 条 sample、MCP 探针。
- `citecheck_npm_test.txt`：`npm test` 失败输出（缺 bun），不作为通过证据。
- `bibtex_verifier_test.txt`、`bibtex_verifier_test_exit.txt`：246 tests / 246 pass / 0 fail。
- `score_validator_probe.txt`：`score.py` 接受不存在行号/错误目录的实测输出。

注意：`clones/` 已移出仓库（约 229.6 MB，含 `.git`、`node_modules`、`.venv`），按 `clones.lock` 的 URL + commit 复现。
