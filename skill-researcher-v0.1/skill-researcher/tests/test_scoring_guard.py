"""最小回归测试：score.py 的三条硬约束。

1. 合法输入 → exit 0，且生成的 03_evaluation.md 里 D1 由 criteria 权重算出；
2. 证据指向的文件被删 → 必须 exit 非 0（不允许"引用了不存在的文件还得分"）；
3. met=true 但不给 evidence → 必须报错并降级为未命中（不允许空口命中）。

只用标准库；自建临时仓，不依赖网络。
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCORE = Path(__file__).resolve().parents[1] / "scripts" / "score.py"

DIMS = [("D2", 15), ("D3", 15), ("D4", 15), ("D5", 15), ("D6", 10), ("D7", 10), ("D8", 5)]


def write(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def build(root: Path, *, drop_evidence_file: bool = False, empty_evidence: bool = False):
    repo = root / "repo"
    (repo / "scripts").mkdir(parents=True)
    (repo / "SKILL.md").write_text("# demo\n\nline3\n", encoding="utf-8")
    (repo / "scripts" / "run.py").write_text("print('ok')\n", encoding="utf-8")

    run = root / "run"
    facts = {
        "repo": "demo/repo",
        "commit": "0" * 40,
        "local_path": str(repo),
        "license": {"file": "LICENSE", "spdx_guess": "MIT"},
        "entry_points": [{"path": "scripts/run.py", "kind": "script"}],
        "key_files": ["SKILL.md"],
        "tests": {"present": False, "count": 0},
        "tree": {"file_count": 2, "loc_total": 4},
        "repo_meta": {"archived": False, "stars": 1, "pushed_at": "2026-12-01T00:00:00Z"},
    }
    evidence = "SKILL.md:1-2" if drop_evidence_file else "SKILL.md:1-1"
    review = {
        "repo": "demo/repo",
        "claims": [{"id": "C1", "claim": "有入口", "verdict": "Confirmed", "evidence": [evidence]}],
        "files_read": [{"path": "SKILL.md", "lines": "1-3", "why": "test"}],
        "verification": [],
        "unverified": ["没有真跑过"],
    }
    dims = []
    for did, mx in DIMS:
        dims.append({
            "id": did, "name": did, "raw": mx - 1, "level": "E2",
            "evidence": ["SKILL.md:1-1"],
            "deductions": [{"points": 1, "reason": "测试扣分"}],
        })
    scores = {
        "repo": "demo/repo",
        "commit": "0" * 40,
        "criteria_hits": [{"id": "M1", "weight": 3, "met": True,
                           "evidence": "" if empty_evidence else "SKILL.md:1-2"}],
        "dimensions": dims,
        "notes": "fixture",
    }
    write(run / "02_audit" / "demo__repo.facts.json", facts)
    write(run / "02_audit" / "demo__repo.review.json", review)
    write(run / "scores" / "demo__repo.json", scores)
    return run


def run_score(run: Path):
    return subprocess.run(
        [sys.executable, str(SCORE), "--run-dir", str(run), "--no-db"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


class TestScoringGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sr_test_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_ok_path_produces_report(self):
        run = build(self.tmp)
        r = run_score(run)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        md = (run / "03_evaluation.md").read_text(encoding="utf-8")
        self.assertIn("demo/repo", md)
        self.assertIn("15/15", md)  # 唯一命中且 weight 全中 → D1 满分

    def test_missing_evidence_file_fails(self):
        run = build(self.tmp, drop_evidence_file=True)
        (self.tmp / "repo" / "SKILL.md").unlink()
        r = run_score(run)
        self.assertNotEqual(r.returncode, 0, "引用了不存在的文件却通过了校验")
        self.assertIn("不存在", r.stdout + r.stderr)

    def test_met_without_evidence_fails(self):
        run = build(self.tmp, empty_evidence=True)
        r = run_score(run)
        self.assertNotEqual(r.returncode, 0, "met=true 无 evidence 却通过了校验")
        self.assertIn("evidence", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
