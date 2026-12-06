# Benchmark-03 证据摘录

本文件只摘录复核结论所需的最短源码/日志行，完整文件仍在对应仓库与 `raw/` 原始输出中。每条均给出 `path:line` 与 commit；行号以该 commit 为准。

## A. 核心 Skill 与脚本

### A1. SKILL.md 明确要求多角度搜索与 path:line

`skill-researcher/SKILL.md:59`
```text
至少 4 组不同角度的查询（能力词 / 制品类型 / 生态聚合 / 代码级特征），记录查询语句、时间、结果数、筛选理由。不要只搜名字里带 "skill" 的仓库。
```

`skill-researcher/SKILL.md:60`
```text
检查点：候选 15–60 个、去重、每个都有"待验证问题"；明显不相关的已剔除并写明理由；深审预算 4–8 个（再多单轮上下文会紧张）。
```

`skill-researcher/SKILL.md:92-95`
```text
| `E0` | 未核实 | 只知道名字/描述 | "未核实" |
| `E1` | 文档声称 | 读了 README/文档，未看实现 | "README 声称" |
| `E2` | 源码确认 | 读到具体文件与行，可引用 | "源码显示" |
| `E3` | 运行验证 | 实际执行并捕获输出/退出码 | "实测通过/实测失败" |
```

`skill-researcher/SKILL.md:97`
```text
引用格式固定为 `path/to/file.py:120-148`（可加一句原文摘录）。**没有 `path:line` 的能力结论不得进入评分。**
```

### A2. gh_search.py 只实现仓库搜索

`skill-researcher/scripts/gh_search.py:150`
```text
    ap.add_argument("--sort", default="stars", choices=["stars", "forks", "updated", "best-match"])
```

`skill-researcher/scripts/gh_search.py:176-180`
```text
        params = {"q": q, "per_page": str(min(args.limit, 100)), "order": "desc"}
        if args.sort != "best-match":
            params["sort"] = args.sort

        st, data, hdrs = api_get("/search/repositories", params)
```

结论：脚本没有 `/search/code`、dependency、reverse dependency、org 枚举或 README 链接扩展入口。

### A3. score.py 不校验行号，且 fail-open

`skill-researcher/scripts/score.py:78-90`
```text
    def file_ok(self, path: str) -> bool:
        p = norm_path(path)
        if not p:
            return False
        if self.root:
            full = os.path.join(self.root, p.replace("/", os.sep))
            if os.path.isfile(full):
                return True
            base = p.split("/")[-1]
            for dirpath, _, filenames in os.walk(self.root):
                if base in filenames:
                    return True
            return False
        return True
```

`skill-researcher/scripts/score.py:93-100`
```text
    def check_ref(self, ref: str, where: str) -> bool:
        parsed = strip_ref(ref)
        if parsed is None:
            return True
        path, _lines = parsed
        if not self.file_ok(path):
            self.errors.append(f"{where}: 证据文件不存在 -> {ref}")
            return False
        return True
```

`skill-researcher/scripts/score.py:206-209`
```text
        root = facts.get("local_path")
        if root and not os.path.isdir(root):
            root = None
        ck = Checker(root)
```

`skill-researcher/scripts/score.py:280-283`
```text
            if c.get("verdict") in ("Confirmed", "Partial", "Contradicted") and not c.get("evidence"):
                all_errors.append(f"{slug}/{c.get('id')}: verdict={c.get('verdict')} 但无 evidence")
            for ref in (c.get("evidence") or []):
                ck.check_ref(str(ref), f"{slug}/{c.get('id')}")
```

`skill-researcher/scripts/score.py:402-409`
```text
        e3 = [f"{repo}/{d['id']}" for repo, d in all_dims if d["level"] == "E3"]
        e2 = sum(1 for _, d in all_dims if d["level"] == "E2")
        note = f"> 共 {len(all_dims)} 个评分维度：E3（实机验证）{len(e3)} 处"
        if e3:
            note += f"（{', '.join(e3)}），其余按 E2 封顶 90%"
        else:
            note += "，全部维度止于 E2 及以下，分数已按对应等级封顶"
        note += f"；E2 共 {e2} 个。分数高不代表「可放心使用」，只代表「证据较多」。"
```

### A4. audit_repo.py 的测试/风险启发式

`skill-researcher/scripts/audit_repo.py:236-242`
```text
def detect_tests(root: str, files: list[tuple[str, int]]) -> dict:
    test_files = [rel for rel, _ in files
                  if re.search(r"(^|/)(tests?|__tests__|spec)/", rel)
                  or re.search(r"(^|/)(test_[^/]+\.py|[^/]+_test\.py|[^/]+\.(test|spec)\.[jt]sx?)$", rel)]
    ci = [rel for rel, _ in files
          if rel.startswith(".github/workflows/") or rel in (".gitlab-ci.yml", "azure-pipelines.yml")]
    return {"present": bool(test_files), "files": test_files[:25], "count": len(test_files), "ci": ci[:10]}
```

`skill-researcher/scripts/audit_repo.py:37`
```text
    ("eval_exec", r"\b(eval|exec)\s*\(", "high", "动态执行字符串"),
```

`skill-researcher/scripts/audit_repo.py:43`
```text
    ("hardcoded_secret", r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]", "high", "疑似硬编码凭据"),
```

## B. Benchmark-02 Doctor 工具漏检链

`skill-researcher-v0.1/runs/benchmark-02/候选项目池.json:3-6`
```text
  "source": "7 batches GitHub search + 1 official-repo point check",
  "total": 163,
  "benchmark01_overlap": 0,
  "shortlist_count": 13,
```

`skill-researcher-v0.1/runs/benchmark-02/候选项目池.json:3660`
```text
      "repo": "xihaian251/ml-research-audit",
```

`skill-researcher-v0.1/runs/benchmark-02/候选项目池.json:3688-3693`
```text
      "query": "experiment provenance machine learning stars:>=20 pushed:>2024-06-01 archived:false",
      "fetched_at": "2026-12-06T15:43:13+08:00",
      "candidate_id": "C105",
      "bucket": "experiment-management",
      "in_benchmark01": false,
      "shortlist": false
```

`skill-researcher-v0.1/runs/benchmark-02/候选项目池.json:5518-5525`
```text
      "candidate_id": "C160",
...
      "repo": "xihaian251/experiment-doctor",
      "url": "https://github.com/xihaian251/experiment-doctor",
```

`skill-researcher-v0.1/runs/benchmark-02/候选项目池.json:5532-5535`
```text
      "candidate_id": "C161",
...
      "source": "post-search targeted audit"
```

`skill-researcher-v0.1/runs/benchmark-02/候选项目池.json:5546-5549`
```text
      "candidate_id": "C162",
...
      "source": "post-search targeted audit"
```

`skill-researcher-v0.1/runs/benchmark-02/候选项目池.json:5560-5563`
```text
      "candidate_id": "C163",
...
      "source": "post-search targeted audit"
```

`skill-researcher-v0.1/runs/benchmark-02/搜索策略.md:18`
```text
- 定点核验：对机制缺口允许直接读取官方仓库元数据，不依赖关键词召回；该行为单独记录，不混入普通搜索统计。
```

`skill-researcher-v0.1/runs/benchmark-02/搜索策略.md:33`
```text
七批普通搜索共 33 条查询，定点核验 1 条，共 34 条。普通搜索累计候选 160 条；`official-repo` 核验追加 Hydra 当前仓，随后又对 3 个 doctor 工具做定点补审，最终候选池 163 条。
```

`xihaian251/ml-research-audit/README.md:19-20` @ `aff49478fcb6da2247d85a0d7bc6bec37786f3ff`（本地 clone 复核）
```text
Four released command-line tools — the **Doctors** — audit those four layers one at a time,
instead of pretending a single tool can infer everything in between.
```

`xihaian251/ml-research-audit/README.md:79-82` @ `aff49478fcb6da2247d85a0d7bc6bec37786f3ff`（本地 clone 复核）
```text
| Dataset | **Dataset Doctor** | Can this evaluation split be trusted? | [xihaian251/dataset-doctor](https://github.com/xihaian251/dataset-doctor) | [`dataset-doctor-audit`](https://pypi.org/project/dataset-doctor-audit/) |
| Experiment | **Experiment Doctor** | How did this run come to exist? | [xihaian251/experiment-doctor](https://github.com/xihaian251/experiment-doctor) | [`experiment-doctor`](https://pypi.org/project/experiment-doctor/) |
| Result | **Result Doctor** | How did these runs become this reported number? | [xihaian251/result-doctor](https://github.com/xihaian251/result-doctor) | [`result-doctor`](https://pypi.org/project/result-doctor/) |
| Paper | **Paper Doctor** | Does this claim match its declared evidence? | [xihaian251/paper-doctor](https://github.com/xihaian251/paper-doctor) | [`paper-doctor`](https://pypi.org/project/paper-doctor/) |
```

## C. Benchmark-03 搜索原始数据

### C1. 基线关键词

`raw/s1_keyword_baseline_log.json:5-32`：4 条查询的 `total_count` 依次为 2、0、1、7；`total_candidates=10`。

```text
"query": "\"reference checker\" citation stars:>=3 archived:false"  -> total_count 2
"query": "\"citation verification\" DOI stars:>=3 archived:false"  -> total_count 0
"query": "\"retraction\" bibliography stars:>=3 archived:false"    -> total_count 1
"query": "\"bibtex\" validator stars:>=3 archived:false"           -> total_count 7
```

### C2. 关键词扩展

`raw/s2_keyword_expansion_log.json:5-32`：4 条查询的 `total_count` 依次为 864、440、270、3155；每条只 `returned=20`，`total_candidates=73`。

```text
crossref in:readme bibtex            -> total 864,  returned 20, taken 20
retraction in:readme citation        -> total 440,  returned 20, taken 19
"reference extraction" in:readme    -> total 270,  returned 20, taken 19
doi in:readme bibliography           -> total 3155, returned 20, taken 15
```

### C3. 生态聚合

`writing-resources/awesome-scientific-writing/README.md:54` @ `f4a041f9b029662debe237ba1098fe793070ccfe`（本地 clone 复核）
```text
- [citecheck](https://github.com/tobiasosDev/citecheck) - Command-line tool that matches BibTeX, RIS, and CSL-JSON references against Crossref and OpenAlex and flags retractions reported by Crossref.
```

### C4. 代码级特征

`raw/github_code_search_401.txt:1-5`
```text
HTTP=401
{
  "message": "Requires authentication",
  "documentation_url": "https://docs.github.com/rest",
  "status": "401"
```

`raw/sourcegraph_openalex_api.txt` 的 `matches` 事件包含：
```text
"repository":"github.com/amos689/paper-preflight"
"path":"docs/spikes/S3-openalex.md"
"lineNumber":18
"commit":"e3c490b97fa1088558b91cf414765c69fb34980a"
```

`raw/sourcegraph_retractionwatch.txt` 的 `matches` 事件包含：
```text
"repository":"github.com/yadnuses/Academic-Detective"
"repository":"github.com/Imbad0202/academic-research-skills-codex"
```

`raw/sourcegraph_crossref_api.txt` 的 `matches` 事件包含：
```text
"repository":"github.com/dr-dumpling/PaperSearch"
"repository":"github.com/ChazY11/medradar"
"repository":"github.com/eval-exec/neomacs"
```

## D. 最终 5 个仓库的关键源码

### D1. paper-preflight（MIT，e3c490b97f）

`src/paper_preflight/verdict.py:1-12`
```text
"""Turn gathered evidence into one verdict per reference, plus findings (docs/adr/0002).

The resolver collects; this module decides. It follows three rules:

* **Positive evidence only.** An error needs a record that contradicts the entry (REF001, REF010),
  an authority saying an identifier does not exist (REF002), or every required source answering
  "no such work" (REF003). An unavailable source is never counted as an answer.
* **Bind before comparing.** Field findings (REF010-REF014) are only reported against a record the
  entry is bound to: one reached through the entry's own identifier, or a single unambiguous
  search candidate.
* **Abstain loudly.** Everything else is ``cannot_determine`` with reason codes (REF090).
"""
```

`src/paper_preflight/verdict.py:850-857`
```text
_STATUS_FINDINGS: dict[str, tuple[str, str, str, Severity | None]] = {
    # status -> (rule, notice, notice_zh, severity override)
    "retracted": ("REF004", "retracted", "撤稿", None),
    "partial_retraction": ("REF004", "partially retracted", "部分撤稿", Severity.WARNING),
    "withdrawn": ("REF004", "withdrawn by the publisher", "被出版方撤回", None),
    "expression_of_concern": ("REF005", "an expression of concern", "关注声明", None),
    "correction": ("REF005", "a published correction", "已发布的更正", Severity.INFO),
}
```

`src/paper_preflight/mcp_server.py:118-132`
```text
def create_server(root: Path, cache_path: Path | None = None) -> FastMCP:
    root = root.resolve()
    # cited works' text (arXiv sources, PDFs) for preflight_cited_passages, next to the cache
    support_folder = (cache_path.parent if cache_path else Path(tempfile.gettempdir())) / "support"
    server = FastMCP("paper-preflight", instructions=INSTRUCTIONS, version=__version__)

    @server.tool(
        annotations=ToolAnnotations(
            title="Check a paper's references",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def preflight_check(
```

`pyproject.toml:9-11`
```text
requires-python = ">=3.11"
license = "MIT"
license-files = ["LICENSE", "THIRD_PARTY_NOTICES.md"]
```

`pyproject.toml:44-45`
```text
[project.scripts]
paper-preflight = "paper_preflight.cli:app"
```

`README.md:33-36`
```text
and dead DOIs. paper-preflight reads your paper (LaTeX, Word, Markdown, Typst, a PDF or a plain
reference list) and asks Crossref, dblp, arXiv, DataCite, PubMed and OpenAlex about every cited
work. It reports what the record says, not what the entry claims.
```

`README.md:47-48`
```text
> **Status: 1.0.** On three weeks of real arXiv papers held out for the release: 0.79 false
> alarms per 100 references, against 409 real problems found ([accuracy](#how-accurate-is-it)).
```

说明：`:47-48` 是作者自报准确率，Benchmark-03 未独立复现，只能记 E1，不能记 E3。

`README.md:121-130`
```text
| A LaTeX project: its folder, main `.tex` or `.bib`; a project that ships only its compiled `.bbl`, as many arXiv sources do, is read from it (checked, never edited) | `paper-preflight check path/to/paper` |
| A Word manuscript: citations inserted by Zotero, Mendeley or EndNote, Word's own sources, or the reference list as typed | `paper-preflight check paper.docx` |
| Typst: `@key` against `#bibliography(...)`, a `.bib` or Hayagriva `.yml` | `paper-preflight check paper.typ` |
| Only the PDF (with the `pdf` extra) | `paper-preflight check paper.pdf` |
| Any arXiv paper: its source is downloaded to a temporary folder, checked and deleted | `paper-preflight check arxiv:2607.06922` |
```

### D2. citecheck（MIT，ee45cc0b39）

`src/quick-check.ts:259-262`
```text
    if (crossref.isRetracted(crWork)) {
      result.retracted = true;
      result.warnings.push("This work has been retracted.");
    }
```

`src/crossref.ts:97-107`
```text
export function isRetracted(work: CrossrefWork): boolean {
  // Crossref marks a retracted original under `updated-by`; a retraction
  // *notice* carries `update-to`. Check both so either record flags it.
  const links = [...(work["update-to"] ?? []), ...(work["updated-by"] ?? [])];
  if (links.some((u) => u.type === "retraction" || u.label?.toLowerCase().includes("retract"))) {
    return true;
  }
  // Crossref also prefixes retracted titles, e.g. "RETRACTED: …" /
  // "RETRACTED ARTICLE: …". The colon keeps this from matching papers that
  // merely study retractions.
  return (work.title ?? []).some((t) => /^\s*retracted(\s+article)?\s*:/i.test(t));
}
```

`src/cli.ts:26-28`
```text
  <file>   A .bib / .bibtex, .ris, or CSL-JSON (.json) bibliography export,
           OR a document to extract references from: .docx, .txt, .md.
           Pass "-" to read a bibliography export from stdin (auto-detects format).
```

`src/cli.ts:30-33`
```text
  --json            Print the full result as JSON (for scripts / CI).
  --only-issues     Hide references that checked out clean.
  --mailto <email>  Use the Crossref/OpenAlex "polite pool" (faster, kinder).
                    Also settable via the CITECHECK_MAILTO env var.
```

`src/mcp.ts:31-79`：注册 `verify_reference`、`check_bibliography`、`check_document` 三个工具；`check_bibliography` 的 description 写明 “Capped at 200 references.”

`README.md:18-19`
```text
No API key. No signup. No account. It only sends each reference's DOI/title to
public scholarly APIs (Crossref, OpenAlex, DOAJ) and prints the result — nothing
```

`skills/verify-sources/SKILL.md:21-26`（本地 clone 摘录）
```text
## How to read the verdicts — DO NOT over-claim

citecheck is deliberately conservative. Report results in the same spirit:

- **not_found / suspicious** → citecheck could not MATCH the reference. This is **not** proof it is fabricated: preprints, books, grey literature, theses and non-English sources are under-represented in Crossref/OpenAlex. Surface it as "I could not verify this — please double-check," not "this is fake."
- **check_failed** → a transient network/rate-limit miss. **Not a problem with the reference.** Do not report it as an issue; offer to retry.
```

### D3. refchecker（MIT，684f9b3dfb）

`backend/cli.py:246-247`
```text
    parser.add_argument("--no-llm", action="store_true",
                        help="Disable the LLM extractor (regex/structural extraction only)")
```

`backend/cli.py:283-284`
```text
    parser.add_argument("--check-retractions", action="store_true",
                        help="Flag cited references that OpenAlex reports as retracted (real signal only)")
```

`backend/cli.py:318-319`
```text
    parser.add_argument("--json", action="store_true",
                        help="Emit the full result as a single JSON document on stdout")
```

`backend/retraction.py:1-11`
```text
"""Retraction signal for cited references, from OpenAlex's real `is_retracted`.

Honesty rules (no fabricated retractions):
  * A reference is flagged "retracted" ONLY when OpenAlex reports
    is_retracted == true for its DOI.
  * No DOI            -> "no_doi"  (cannot be checked).
  * DOI not in OpenAlex -> "unknown" (absence of evidence, never "clean").
  * DOI present, not retracted -> "clean".

The HTTP fetch is injectable so the assembly logic is unit-tested without
network. OpenAlex is free and keyless; we send a mailto for the polite pool.
"""
```

`README.md:137`
```text
| **Input formats** | ArXiv IDs/URLs, PDFs, LaTeX (.tex), BibTeX (.bib/.bbl), plain text |
```

`README.md:179`
```text
| Retraction screening (OpenAlex) | ✅ | ✅ | ✅ `--check-retractions` | ✅ | Flags only references OpenAlex reports retracted |
```

`README.md:186`
```text
| Structured machine-readable output | ✅ | ✅ | ✅ `--json` | ✅ (JSON responses) | Progress to **stderr**, JSON to **stdout** |
```

### D4. Bibtex-Verifier（MIT，7a2cee6c65）

`src/app/api.js:259-281`
```text
const NOTICE_BATCH = 40;

/**
 * Retractions and expressions of concern (Retraction Watch data in CrossRef)
 * for `dois`. Returns Map(lowercase DOI -> { kind, doi }). Throws
 * TransientLookupError when CrossRef is unreachable.
 */
export async function fetchEditorialNotices(dois) {
  const notices = new Map();
  const list = checkableDois(dois);
  for (let i = 0; i < list.length; i += NOTICE_BATCH) {
    const batch = list.slice(i, i + NOTICE_BATCH);
    const data = await fetchJSON(CROSSREF_API, {
      filter: batch.map(d => `doi:${d}`).join(","), rows: String(batch.length), select: "DOI,updated-by",
    });
    // A rejected request (HTTP 4xx) is a failed check, not "no retractions".
    if (!Array.isArray(data?.message?.items)) throw new TransientLookupError("retraction check rejected");
    for (const item of data.message.items) {
      const notice = editorialNotice(item["updated-by"]);
      if (notice && item.DOI) notices.set(item.DOI.toLowerCase(), notice);
    }
  }
  return notices;
}
```

`src/lib/checks.js:118-132`
```text
const RETRACTION_TYPES = new Set(["retraction", "withdrawal", "removal"]);

/**
 * Reduce CrossRef's `updated-by` list (Retraction Watch data) to the notice
 * that matters: `{ kind: "retracted" | "concern", doi }`, or null. Corrections
 * and errata are not reported.
 */
export function editorialNotice(updatedBy) {
  const updates = (updatedBy || []).map(u => ({
    type: String(u?.type || "").toLowerCase().replace(/[^a-z]+/g, "_"), doi: u?.DOI || "",
  }));
  const retraction = updates.find(u => RETRACTION_TYPES.has(u.type));
  if (retraction) return { kind: "retracted", doi: retraction.doi };
  const concern = updates.find(u => u.type === "expression_of_concern");
  return concern ? { kind: "concern", doi: concern.doi } : null;
}
```

`README.md:29`
```text
Runs **100% in your browser** — no install, no server, no account. Only paper titles, DOIs and arXiv IDs are sent to public APIs ([Semantic Scholar](https://www.semanticscholar.org/), [CrossRef](https://www.crossref.org/), and [OpenAlex](https://openalex.org/) as a fallback); your `.bib` never leaves your machine.
```

`README.md:47-49`
```text
- **Multi-source** checks (Semantic Scholar + CrossRef, with OpenAlex fallback)
...
- **Retraction warnings** — matched papers are checked against Retraction Watch data (via CrossRef)
```

`README.md:104-106`
```text
| `src/lib/` | Pure logic (parsing, matching, comparison, export) — no DOM, no network |
| `src/app/` | Browser UI and network code (ES modules, entry point `main.js`) |
| `tests/` | Node tests (`npm test`) |
```

### D5. BibGuard（无 License，ea5bc25ea7）

`main.py:355-359`
```text
    # Retraction lookups (F1)
    if config.submission_extra.retraction:
        try:
            findings = RetractionChecker().check_entries(entries)
            report_gen.set_retraction_findings(findings)
```

`src/fetchers/retraction_fetcher.py:34-38`
```text
    BASE_URL = "https://api.crossref.org/works"

    # We treat any of these as a hard red flag
    HARD_FLAGS = {"retraction", "withdrawal", "removal"}
    SOFT_FLAGS = {"expression-of-concern", "correction", "erratum"}
```

`src/fetchers/retraction_fetcher.py:73-84`
```text
        msg = data.get("message", {}) or {}
        # CrossRef puts retraction notices under "update-to": [{"DOI": ..., "type": "retraction", ...}]
        # and the *original* paper that is retracted has the notice as `update-to` or in `relation`.
        notices = []
        for upd in msg.get("update-to") or []:
            t = (upd.get("type") or "").lower().replace("_", "-")
            if t:
                notices.append((t, upd.get("DOI", ""), upd.get("label", "")))
        # Some retraction *notices themselves* have type:"retraction" in the work itself.
        msg_type = (msg.get("type") or "").lower()
        if msg_type in self.HARD_FLAGS:
            notices.append((msg_type, doi, msg.get("title", [""])[0] if msg.get("title") else ""))
```

`README.md:11-12`
```text
- **BibGuard** is a comprehensive quality-assurance tool for academic papers. It validates every bibliography entry against real-world databases, checks LaTeX submission quality, flags retracted DOIs and broken URLs, and uses an LLM (optional) to verify that cited papers actually support your claims.
- AI coding assistants and writing tools often hallucinate plausible-sounding but non-existent references. **BibGuard** verifies the existence of every entry against multiple databases (arXiv, CrossRef, DBLP, Semantic Scholar, OpenAlex, Google Scholar) and produces a single, beautiful, self-contained HTML report you can open offline.
```

`test/` 目录只有两个报告夹具，没有测试代码：
```text
report.html  73625 bytes
report.json  67184 bytes
```

`02_audit/thinkwee__BibGuard.facts.json:95-100`
```text
        "present": true,
        "files": [
          "test/report.html",
          "test/report.json"
        ],
        "count": 2,
```

`02_audit/thinkwee__BibGuard.facts.json:14`
```text
      "license": null,
```

### D6. hallucinator（AGPL-3.0，bd07760071；候选阶段排除）

`README.md:30`
```text
curl -sSf https://hallucinator.science/install.sh | sh
```

`README.md:43`
```text
curl -sSf https://hallucinator.science/install-cli.sh | sh
```

`LICENSE:1-3`
```text
Hallucinated Reference Detector
Copyright (C) 2025 Gianluca Stringhini

This program is free software: you can redistribute it and/or modify
```

## E. 运行/校验原始输出

`raw/score_validator_probe.txt:1-4`
```text
src/cli.ts:99999 => True errors: []
no/such/dir/cli.ts:1 => True errors: []
src/quick-check.ts:10-20 => True errors: []
README.md:9999 => True errors: []
```

`raw/paper_preflight_pytest.txt` 末行
```text
1405 passed, 1 skipped in 67.54s
```

`raw/paper_preflight_demo_exit.txt`
```text
EXIT=1
```

`raw/citecheck_version.txt`
```text
1.4.0
```

`raw/citecheck_sample_exit.txt`
```text
EXIT=1
```

`raw/bibtex_verifier_test.txt` 末行
```text
246 tests, 246 pass, 0 fail
```

`raw/bibtex_verifier_test_exit.txt`
```text
EXIT=0
```
