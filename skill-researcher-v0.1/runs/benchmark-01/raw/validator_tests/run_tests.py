#!/usr/bin/env python3
"""Black-box tests for skill-researcher V0.1 score.py.

Does not modify score.py. Each case either calls a public helper or runs
score.py on a synthetic run directory and records stdout/exit code.
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

SCORE_PY = r"D:\Temp\sr_publish\diaoyan\skill-researcher-v0.1\skill-researcher\scripts\score.py"
OUT = r"D:\Temp\sr_publish\diaoyan\skill-researcher-v0.1\runs\benchmark-01\raw\validator_tests\results.json"

spec = importlib.util.spec_from_file_location("score_v01", SCORE_PY)
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)

results = []


def add(cid, question, expected, actual, reproduced, detail=""):
    results.append({
        "id": cid,
        "question": question,
        "expected": expected,
        "actual": actual,
        "defect_reproduced": bool(reproduced),
        "detail": detail,
    })


def make_root():
    root = tempfile.mkdtemp(prefix="bench01_validator_")
    os.makedirs(os.path.join(root, "src"), exist_ok=True)
    with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
        f.write("# Test\nThis README does not implement a fixed-commit clone.\n")
    with open(os.path.join(root, "src", "foo.py"), "w", encoding="utf-8") as f:
        f.write("a = 1\nb = 2\nc = 3\n")
    return root


def make_run(name, local_path, claim_evidence, files_read, criteria_evidence,
             dimension_evidence="README.md:1", deduction_evidence="docs/nope.py:1",
             facts_commit="a" * 40, review_commit="b" * 40, score_commit="c" * 40,
             claim_verdict="Confirmed", claim_evidence_level=None):
    run = os.path.join(tempfile.mkdtemp(prefix="bench01_run_"), name)
    os.makedirs(os.path.join(run, "02_audit"))
    os.makedirs(os.path.join(run, "scores"))
    facts = {
        "repo": "test/repo",
        "commit": facts_commit,
        "local_path": local_path,
        "license": {"spdx_guess": "MIT"},
        "repo_meta": {"archived": False, "stars": 1},
        "key_files": ["README.md"],
        "entry_points": [],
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
        "repo": "test/repo",
        "commit": review_commit,
        "slug": name,
        "claims": [claim],
        "files_read": [{"path": p, "what": "synthetic"} for p in files_read],
        "unverified": [],
        "verification": [],
        "review_mode": "static",
    }
    dims = []
    for did, maxv, raw in [("D2", 15, 12), ("D3", 15, 15), ("D4", 15, 15),
                           ("D5", 15, 15), ("D6", 10, 10), ("D7", 10, 10), ("D8", 5, 5)]:
        d = {"id": did, "raw": raw, "level": "E2", "reason": "synthetic",
             "evidence": [dimension_evidence], "deductions": []}
        if did == "D2":
            d["deductions"] = [{"points": 3, "reason": "synthetic deduction",
                                "evidence": deduction_evidence}]
        dims.append(d)
    score_obj = {
        "repo": "test/repo",
        "commit": score_commit,
        "notes": "synthetic validator test",
        "criteria_hits": [{"id": "M1", "weight": 3, "met": True, "evidence": criteria_evidence}],
        "dimensions": dims,
    }
    json.dump(facts, open(os.path.join(run, "02_audit", name + ".facts.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(review, open(os.path.join(run, "02_audit", name + ".review.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(score_obj, open(os.path.join(run, "scores", name + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    return run


def run_score(run):
    p = subprocess.run([sys.executable, SCORE_PY, "--run-dir", run, "--no-db"],
                       capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout.strip(), p.stderr.strip()


root = make_root()

# 1. line number outside file
ck = score.Checker(root)
ok = ck.check_ref("src/foo.py:9999", "test")
add("T1", "是否验证 path:line 的行号有效", "应拒绝 9999 行（文件只有 3 行）",
    f"check_ref 返回 {ok}，errors={ck.errors}", ok is True,
    "strip_ref 解析了行号，但 check_ref 丢弃 _lines，只查文件存在。")

# 2. line range outside file
ck = score.Checker(root)
ok = ck.check_ref("src/foo.py:9999-10000", "test")
add("T2", "是否验证 path:line-line 的完整范围", "应拒绝越界范围",
    f"check_ref 返回 {ok}，errors={ck.errors}", ok is True,
    "check_ref 只接收 path，不接收 line range。")

# 3. line zero
ck = score.Checker(root)
ok = ck.check_ref("src/foo.py:0", "test")
add("T3", "是否拒绝 0 行", "应拒绝 line=0",
    f"check_ref 返回 {ok}", ok is True, "行号从未被解析成整数或校验范围。")

# 4. basename fallback
ck = score.Checker(root)
ok = ck.check_ref("docs/README.md:1", "test")
add("T4", "路径写错但 basename 存在时是否放行", "应拒绝不存在的 docs/README.md",
    f"check_ref 返回 {ok}", ok is True,
    "file_ok 在精确路径失败后遍历 root，按 basename 命中 README.md。")

# 5. bare filename, no line
ck = score.Checker(root)
ok = ck.check_ref("README.md", "test")
add("T5", "是否强制 path:line", "应拒绝没有行号的 README.md",
    f"check_ref 返回 {ok}", ok is True,
    "strip_ref 的 m2 分支接受裸文件名，返回 lines=''。")

# 6. non-file refs
ck = score.Checker(root)
ok = ck.check_ref("facts.entry_points", "test")
add("T6", "是否接受 facts.* / verification / URL 等非文件引用", "应拒绝或单独标注为非源码证据",
    f"check_ref 返回 {ok}", ok is True,
    "strip_ref 对 facts./verification/null/n/a/-/URL 返回 None，check_ref 直接放行。")

# 7. local_path missing -> fail open
ok = score.Checker(None).check_ref("ghost.py:1", "test")
add("T7", "local_path 不存在时是否错误放行", "应报错或拒绝所有路径",
    f"Checker(None).check_ref 返回 {ok}", ok is True,
    "main() 在 local_path 不是目录时把 root 设为 None；file_ok(None) 对任意路径返回 True。")

# 8. AGPL can still get A
verdict, reason = score.suggest_verdict({
    "d1": 12, "scores": {"D7": 8}, "normalized": 80,
    "license": "AGPL-3.0", "archived": False,
})
add("T8", "License 门槛是否只排除 none/unknown", "AGPL-3.0 不应被判 A",
    f"suggest_verdict 返回 {verdict} / {reason}", verdict == "A",
    "A 门槛只检查 license 非空，不检查 AGPL/GPL 等 copyleft 限制。")

# 9. B is never returned
verdict, reason = score.suggest_verdict({
    "d1": 10, "scores": {"D7": 8}, "normalized": 60,
    "license": "MIT", "archived": False,
})
add("T9", "脚本是否实现 B 档", "应能返回 B（组合使用）",
    f"suggest_verdict 返回 {verdict} / {reason}", verdict != "B",
    "脚本只有 A/C/D 分支；B 只在报告层人工判定。这是设计限制，不是本次改判依据。")

# 10. README self-report + no claim-level evidence_level + missing commit match
run_readme = make_run(
    "readme_run", root,
    claim_evidence="README.md:1", files_read=["README.md"],
    criteria_evidence="README.md:1", dimension_evidence="README.md:1",
    deduction_evidence="docs/nope.py:1",
    facts_commit="a" * 40, review_commit="b" * 40, score_commit="c" * 40,
    claim_evidence_level=None,
)
code, out, err = run_score(run_readme)
add("T10", "README 自述能否单独支撑源码机制 claim；claim 是否强制证据等级；commit 是否必须一致",
    "应拒绝 README-only 机制 claim、拒绝无 evidence_level 的 claim、拒绝三方 commit 不一致",
    f"score.py exit={code}; stdout={out[:500]}", code == 0,
    "README 第 1 行是 '# Test'，明确不实现 fixed-commit clone；score.py 仍通过。claim 没有 evidence_level；facts/review/score 的 commit 分别是 a/b/c。")

# 11. local_path missing + ghost files + denominator loophole + deduction evidence unchecked
run_missing = make_run(
    "missing_run", r"Z:\definitely-missing-bench01",
    claim_evidence="README.md:1", files_read=["ghost.py"],
    criteria_evidence="ghost.py:1", dimension_evidence="ghost.py:1",
    deduction_evidence="alsoghost.py:999",
)
code, out, err = run_score(run_missing)
add("T11", "local_path 缺失 + ghost 文件 + 只给 1 条 criteria + deduction 证据不存在",
    "应报错：路径不存在、criteria 不完整、扣分证据不存在",
    f"score.py exit={code}; stdout={out[:700]}", code == 0,
    "root=None 放行 ghost.py；criteria_hits 只有 M1，den=3，D1=15；deductions[].evidence 从未被 check_ref。")

# 12. arbitrary verdict string with evidence
run_verdict = make_run(
    "verdict_run", root,
    claim_evidence="README.md:1", files_read=["README.md"],
    criteria_evidence="README.md:1", claim_verdict="MadeUpVerdict",
    claim_evidence_level="E9",
)
code, out, err = run_score(run_verdict)
add("T12", "是否校验 claim verdict 枚举与 evidence_level 取值", "应拒绝 MadeUpVerdict / E9",
    f"score.py exit={code}; stdout={out[:500]}", code == 0,
    "verdict 只用于字符串比较；evidence_level 在 claim 上完全没有读取。")

# Persist
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({
        "score_py": SCORE_PY,
        "score_py_sha256": __import__("hashlib").sha256(open(SCORE_PY, "rb").read()).hexdigest(),
        "cases": results,
        "summary": {
            "total": len(results),
            "defects_reproduced": sum(1 for r in results if r["defect_reproduced"]),
        },
    }, f, ensure_ascii=False, indent=1)

print(json.dumps({"summary": {"total": len(results), "defects_reproduced": sum(1 for r in results if r["defect_reproduced"])},
                  "cases": [{"id": r["id"], "reproduced": r["defect_reproduced"], "actual": r["actual"]} for r in results]},
                 ensure_ascii=False, indent=1))
