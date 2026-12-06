#!/usr/bin/env python3
"""Black-box tests for skill-researcher V0.1 score.py.

This file is intentionally location-independent. By default it walks up from
its own location to the repository root, then resolves the actual score.py at::

    skill-researcher-v0.1/skill-researcher/scripts/score.py

The literal path mentioned in the audit (``skill-researcher-v0.1/scripts/score.py``)
is also checked as a secondary candidate, but it is not the current layout.
Every candidate path is printed in the error if discovery fails.

The 12 test intents are unchanged from the previous version. The script only
records evidence about score.py; it never edits score.py.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

RESULTS = []
SCORE_PATH: Path | None = None
SCORE_MODULE = None
SCORE_SHA256: str | None = None
REPO_ROOT: Path | None = None
LOOKUP_CANDIDATES: list[Path] = []


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def find_repo_root(start: Path) -> Path:
    """Walk upward until the repository marker is found."""
    for parent in [start, *start.parents]:
        if (parent / "skill-researcher-v0.1").is_dir() or (parent / ".git").is_dir():
            return parent
    return start


def default_score_candidates(repo_root: Path) -> list[Path]:
    return [
        repo_root / "skill-researcher-v0.1" / "skill-researcher" / "scripts" / "score.py",
        repo_root / "skill-researcher-v0.1" / "scripts" / "score.py",
    ]


def resolve_score_py(explicit: str | None, repo_root: Path) -> tuple[Path, list[Path]]:
    candidates = default_score_candidates(repo_root)
    if explicit:
        p = Path(explicit).expanduser()
        if not p.is_absolute():
            p = (Path.cwd() / p).resolve()
        if not p.is_file():
            raise FileNotFoundError(
                f"--score-py not found: {p}\n"
                f"default lookup candidates were:\n" + "\n".join(f"  - {x}" for x in candidates)
            )
        return p, candidates
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve(), candidates
    raise FileNotFoundError(
        "score.py not found. Checked:\n"
        + "\n".join(f"  - {x}" for x in candidates)
        + "\nUse --score-py PATH to point at score.py explicitly."
    )


def load_score_module(score_py: Path):
    spec = importlib.util.spec_from_file_location("score_v01", str(score_py))
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot create import spec for {score_py}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def add(cid: str, test_name: str, input_condition: str, expected: str,
        actual: str, exit_code: int, reproduced: bool, detail: str = "",
        command: str | None = None) -> None:
    RESULTS.append({
        "id": cid,
        "test_name": test_name,
        "input_condition": input_condition,
        "expected": expected,
        "actual": actual,
        "exit_code": int(exit_code),
        "defect_reproduced": bool(reproduced),
        "detail": detail,
        **({"command": command} if command else {}),
    })


def make_root() -> Path:
    root = Path(tempfile.mkdtemp(prefix="bench01_validator_"))
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text(
        "# Test\nThis README does not implement a fixed-commit clone.\n",
        encoding="utf-8",
    )
    (root / "src" / "foo.py").write_text("a = 1\nb = 2\nc = 3\n", encoding="utf-8")
    return root


def make_run(name: str, local_path: str, claim_evidence: str, files_read: list[str],
             criteria_evidence: str, dimension_evidence: str = "README.md:1",
             deduction_evidence: str = "docs/nope.py:1",
             facts_commit: str = "a" * 40, review_commit: str = "b" * 40,
             score_commit: str = "c" * 40,
             claim_verdict: str = "Confirmed",
             claim_evidence_level: str | None = None) -> Path:
    run = Path(tempfile.mkdtemp(prefix="bench01_run_")) / name
    (run / "02_audit").mkdir(parents=True)
    (run / "scores").mkdir(parents=True)
    facts = {
        "repo": "test/repo", "commit": facts_commit, "local_path": local_path,
        "license": {"spdx_guess": "MIT"},
        "repo_meta": {"archived": False, "stars": 1},
        "key_files": ["README.md"], "entry_points": [],
    }
    claim = {
        "id": "C1",
        "statement": "This repository implements a fixed-commit clone and symbol locator.",
        "verdict": claim_verdict,
        "evidence": [claim_evidence],
    }
    if claim_evidence_level:
        claim["evidence_level"] = claim_evidence_level
    review = {
        "repo": "test/repo", "commit": review_commit, "slug": name,
        "claims": [claim],
        "files_read": [{"path": p, "what": "synthetic"} for p in files_read],
        "unverified": [], "verification": [], "review_mode": "static",
    }
    dims = []
    for did, _maxv, raw in [("D2", 15, 12), ("D3", 15, 15), ("D4", 15, 15),
                            ("D5", 15, 15), ("D6", 10, 10), ("D7", 10, 10), ("D8", 5, 5)]:
        d = {"id": did, "raw": raw, "level": "E2", "reason": "synthetic",
             "evidence": [dimension_evidence], "deductions": []}
        if did == "D2":
            d["deductions"] = [{"points": 3, "reason": "synthetic deduction",
                                "evidence": deduction_evidence}]
        dims.append(d)
    score_obj = {
        "repo": "test/repo", "commit": score_commit, "notes": "synthetic validator test",
        "criteria_hits": [{"id": "M1", "weight": 3, "met": True, "evidence": criteria_evidence}],
        "dimensions": dims,
    }
    for filename, payload in [
        (run / "02_audit" / f"{name}.facts.json", facts),
        (run / "02_audit" / f"{name}.review.json", review),
        (run / "scores" / f"{name}.json", score_obj),
    ]:
        filename.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return run


def run_score(run: Path) -> tuple[int, str, str, str]:
    cmd = [sys.executable, str(SCORE_PATH), "--run-dir", str(run), "--no-db"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout.strip(), p.stderr.strip(), subprocess.list2cmdline(cmd)


def main() -> int:
    global SCORE_PATH, SCORE_MODULE, SCORE_SHA256, REPO_ROOT, LOOKUP_CANDIDATES
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score-py", help="explicit score.py path; default auto-discovers from repo root")
    parser.add_argument("--out", help="results JSON path; default <script-dir>/results.json")
    parser.add_argument("--label", default="current_environment",
                        help="label written into the result, e.g. current_environment or cross_path_simulation")
    args = parser.parse_args()

    script_path = Path(__file__).resolve()
    REPO_ROOT = find_repo_root(script_path.parent)
    SCORE_PATH, LOOKUP_CANDIDATES = resolve_score_py(args.score_py, REPO_ROOT)
    SCORE_SHA256 = sha256(SCORE_PATH)
    before_sha = SCORE_SHA256
    SCORE_MODULE = load_score_module(SCORE_PATH)
    score = SCORE_MODULE

    root = make_root()

    # 1. line number outside file
    ck = score.Checker(str(root))
    ok = ck.check_ref("src/foo.py:9999", "test")
    add("T1", "是否验证 path:line 的行号有效", "src/foo.py:9999（文件仅 3 行）",
        "应拒绝 9999 行", f"check_ref 返回 {ok}，errors={ck.errors}", 0, ok is True,
        "strip_ref 解析了行号，但 check_ref 丢弃 _lines，只查文件存在。")

    # 2. line range outside file
    ck = score.Checker(str(root))
    ok = ck.check_ref("src/foo.py:9999-10000", "test")
    add("T2", "是否验证 path:line-line 的完整范围", "src/foo.py:9999-10000（文件仅 3 行）",
        "应拒绝越界范围", f"check_ref 返回 {ok}，errors={ck.errors}", 0, ok is True,
        "check_ref 只接收 path，不接收 line range。")

    # 3. line zero
    ck = score.Checker(str(root))
    ok = ck.check_ref("src/foo.py:0", "test")
    add("T3", "是否拒绝 0 行", "src/foo.py:0",
        "应拒绝 line=0", f"check_ref 返回 {ok}", 0, ok is True,
        "行号从未被解析成整数或校验范围。")

    # 4. basename fallback
    ck = score.Checker(str(root))
    ok = ck.check_ref("docs/README.md:1", "test")
    add("T4", "路径写错但 basename 存在时是否放行", "docs/README.md:1（实际只有 README.md）",
        "应拒绝不存在的 docs/README.md", f"check_ref 返回 {ok}", 0, ok is True,
        "file_ok 在精确路径失败后遍历 root，按 basename 命中 README.md。")

    # 5. bare filename, no line
    ck = score.Checker(str(root))
    ok = ck.check_ref("README.md", "test")
    add("T5", "是否强制 path:line", "README.md（无行号）",
        "应拒绝没有行号的 README.md", f"check_ref 返回 {ok}", 0, ok is True,
        "strip_ref 的 m2 分支接受裸文件名，返回 lines=''。")

    # 6. non-file refs
    ck = score.Checker(str(root))
    ok = ck.check_ref("facts.entry_points", "test")
    add("T6", "是否接受 facts.* / verification / URL 等非文件引用",
        "facts.entry_points", "应拒绝或单独标注为非源码证据",
        f"check_ref 返回 {ok}", 0, ok is True,
        "strip_ref 对 facts./verification/null/n/a/-/URL 返回 None，check_ref 直接放行。")

    # 7. local_path missing -> fail open
    ok = score.Checker(None).check_ref("ghost.py:1", "test")
    add("T7", "local_path 不存在时是否错误放行", "Checker(None).check_ref('ghost.py:1')",
        "应报错或拒绝所有路径", f"Checker(None).check_ref 返回 {ok}", 0, ok is True,
        "main() 在 local_path 不是目录时把 root 设为 None；file_ok(None) 对任意路径返回 True。")

    # 8. AGPL can still get A
    verdict, reason = score.suggest_verdict({
        "d1": 12, "scores": {"D7": 8}, "normalized": 80,
        "license": "AGPL-3.0", "archived": False,
    })
    add("T8", "License 门槛是否只排除 none/unknown", "AGPL-3.0、d1=12、D7=8、norm=80",
        "AGPL-3.0 不应被判 A", f"suggest_verdict 返回 {verdict} / {reason}", 0, verdict == "A",
        "A 门槛只检查 license 非空，不检查 AGPL/GPL 等 copyleft 限制。")

    # 9. B is never returned
    verdict, reason = score.suggest_verdict({
        "d1": 10, "scores": {"D7": 8}, "normalized": 60,
        "license": "MIT", "archived": False,
    })
    add("T9", "脚本是否实现 B 档", "d1=10、D7=8、norm=60、MIT",
        "应能返回 B（组合使用）", f"suggest_verdict 返回 {verdict} / {reason}", 0, verdict != "B",
        "脚本只有 A/C/D 分支；B 只在报告层人工判定。这是设计限制，不是本次改判依据。")

    # 10. README self-report + no claim-level evidence_level + missing commit match
    run_readme = make_run(
        "readme_run", str(root),
        claim_evidence="README.md:1", files_read=["README.md"],
        criteria_evidence="README.md:1", dimension_evidence="README.md:1",
        deduction_evidence="docs/nope.py:1",
        facts_commit="a" * 40, review_commit="b" * 40, score_commit="c" * 40,
        claim_evidence_level=None,
    )
    code, out, err, cmd = run_score(run_readme)
    add("T10", "README 自述能否单独支撑源码机制 claim；claim 是否强制证据等级；commit 是否必须一致",
        "claim 仅 README.md:1、无 evidence_level；facts/review/score commit=a/b/c",
        "应拒绝 README-only 机制 claim、拒绝无 evidence_level 的 claim、拒绝三方 commit 不一致",
        f"score.py exit={code}; stdout={out[:500]}", code, code == 0,
        "README 第 1 行是 '# Test'，明确不实现 fixed-commit clone；score.py 仍通过。claim 没有 evidence_level；facts/review/score 的 commit 分别是 a/b/c。", cmd)

    # 11. local_path missing + ghost files + denominator loophole + deduction evidence unchecked
    run_missing = make_run(
        "missing_run", r"Z:\definitely-missing-bench01",
        claim_evidence="README.md:1", files_read=["ghost.py"],
        criteria_evidence="ghost.py:1", dimension_evidence="ghost.py:1",
        deduction_evidence="alsoghost.py:999",
    )
    code, out, err, cmd = run_score(run_missing)
    add("T11", "local_path 缺失 + ghost 文件 + 只给 1 条 criteria + deduction 证据不存在",
        "local_path=Z:\\definitely-missing-bench01；criteria 只有 M1；deduction=alsoghost.py:999",
        "应报错：路径不存在、criteria 不完整、扣分证据不存在",
        f"score.py exit={code}; stdout={out[:700]}", code, code == 0,
        "root=None 放行 ghost.py；criteria_hits 只有 M1，den=3，D1=15；deductions[].evidence 从未被 check_ref。", cmd)

    # 12. arbitrary verdict string with evidence
    run_verdict = make_run(
        "verdict_run", str(root),
        claim_evidence="README.md:1", files_read=["README.md"],
        criteria_evidence="README.md:1", claim_verdict="MadeUpVerdict",
        claim_evidence_level="E9",
    )
    code, out, err, cmd = run_score(run_verdict)
    add("T12", "是否校验 claim verdict 枚举与 evidence_level 取值",
        "claim verdict=MadeUpVerdict；evidence_level=E9",
        "应拒绝 MadeUpVerdict / E9", f"score.py exit={code}; stdout={out[:500]}", code, code == 0,
        "verdict 只用于字符串比较；evidence_level 在 claim 上完全没有读取。", cmd)

    after_sha = sha256(SCORE_PATH)
    if after_sha != before_sha:
        raise RuntimeError(f"score.py changed during tests: {before_sha} -> {after_sha}")

    out_path = Path(args.out).expanduser() if args.out else script_path.with_name("results.json")
    if not out_path.is_absolute():
        out_path = (Path.cwd() / out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema": "benchmark-01-validator-tests/v2",
        "run_label": args.label,
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "environment": {
            "os": f"{platform.system()} {platform.release()}",
            "platform": platform.platform(),
            "python_version": sys.version.split()[0],
            "python_executable": sys.executable,
            "is_windows": os.name == "nt",
            "cwd": str(Path.cwd()),
            "script_path": str(script_path),
            "repo_root": str(REPO_ROOT),
            "score_py_path": str(SCORE_PATH),
            "score_py_sha256": SCORE_SHA256,
            "default_lookup_candidates": [str(x) for x in LOOKUP_CANDIDATES],
            "score_py_unchanged_after_run": after_sha == before_sha,
        },
        "cases": RESULTS,
        "summary": {
            "total": len(RESULTS),
            "defects_reproduced": sum(1 for r in RESULTS if r["defect_reproduced"]),
            "failed_to_reproduce": sum(1 for r in RESULTS if not r["defect_reproduced"]),
        },
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({
        "run_label": args.label,
        "score_py": str(SCORE_PATH),
        "score_py_sha256": SCORE_SHA256,
        "summary": payload["summary"],
        "out": str(out_path),
    }, ensure_ascii=False, indent=1))
    shutil.rmtree(root, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
