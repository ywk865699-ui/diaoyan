"""回归测试：证据路径、行号、角色和 E3 运行记录。

覆盖：
- 有效文件 + 有效行号 / 多行范围
- 不存在文件 / 不存在目录 / 越界行号 / 反向行号 / 空引用
- 路径穿越 / 绝对路径
- 无法读取的文件（注入 PermissionError）
- README 冒充运行证据 / 测试源码冒充测试通过 / 静态源码冒充运行验证
- 合法 E3（带 scope/exit 的运行记录）可以通过
- facts.local_path 缺失时必须失败，不允许 fail-open
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCORE = ROOT / "scripts" / "score.py"
SPEC = importlib.util.spec_from_file_location("sr_score", SCORE)
score = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(score)

DIMS = [("D2", 15), ("D3", 15), ("D4", 15), ("D5", 15), ("D6", 10), ("D7", 10), ("D8", 5)]


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def build_fixture(
    root: Path,
    *,
    evidence: str = "scripts/run.py:1",
    level: str = "E2",
    verification: list[dict] | None = None,
    include_local_path: bool = True,
):
    repo = root / "repo"
    (repo / "scripts").mkdir(parents=True)
    (repo / "tests").mkdir(parents=True)
    (repo / "SKILL.md").write_text("# demo\n\nline3\n", encoding="utf-8")
    (repo / "README.md").write_text("# demo\n\nline3\n", encoding="utf-8")
    (repo / "scripts" / "run.py").write_text("print('ok')\n", encoding="utf-8")
    (repo / "scripts" / "multi.py").write_text("a\nb\nc\n", encoding="utf-8")
    (repo / "tests" / "test_run.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")

    run = root / "run"
    facts = {
        "repo": "demo/repo",
        "commit": "0" * 40,
        "license": {"file": "LICENSE", "spdx_guess": "MIT"},
        "entry_points": [{"path": "scripts/run.py", "kind": "script"}],
        "key_files": ["scripts/run.py"],
        "tests": {"present": True, "count": 1},
        "tree": {"file_count": 5, "loc_total": 10},
        "repo_meta": {"archived": False, "stars": 1, "pushed_at": "2026-12-01T00:00:00Z"},
    }
    if include_local_path:
        facts["local_path"] = str(repo)

    review = {
        "repo": "demo/repo",
        "commit": "0" * 40,
        "claims": [{
            "id": "C1",
            "claim": "有入口",
            "verdict": "Confirmed",
            "evidence": [evidence],
        }],
        "files_read": [{"path": "scripts/run.py", "lines": "1-1", "why": "test"}],
        "verification": verification or [],
        "unverified": [],
    }
    dims = []
    for did, mx in DIMS:
        dims.append({
            "id": did,
            "name": did,
            "raw": mx - 1,
            "level": "E3" if did == "D5" and level == "E3" else "E2",
            "evidence": [evidence],
            "verification_scope": "local" if did == "D5" and level == "E3" else "",
            "verification_ids": ["V1"] if did == "D5" and level == "E3" else [],
            "deductions": [{"points": 1, "reason": "测试扣分"}],
        })
    scores = {
        "repo": "demo/repo",
        "commit": "0" * 40,
        "criteria_hits": [{
            "id": "M1", "weight": 3, "met": True, "evidence": "scripts/run.py:1",
        }],
        "dimensions": dims,
        "notes": "fixture",
    }
    write_json(run / "02_audit" / "demo__repo.facts.json", facts)
    write_json(run / "02_audit" / "demo__repo.review.json", review)
    write_json(run / "scores" / "demo__repo.json", scores)
    return run


def run_score(run: Path):
    return subprocess.run(
        [sys.executable, str(SCORE), "--run-dir", str(run), "--no-db"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


class TestEvidenceGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sr_evidence_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def assert_fail(self, run: Path, *needles: str):
        r = run_score(run)
        output = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, output)
        for needle in needles:
            self.assertIn(needle, output)
        return output

    def test_valid_file_and_line_passes(self):
        r = run_score(build_fixture(self.tmp))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_valid_multiline_passes(self):
        r = run_score(build_fixture(self.tmp, evidence="scripts/multi.py:1-3"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_file_fails(self):
        self.assert_fail(build_fixture(self.tmp, evidence="scripts/no_such.py:1"), "不存在")

    def test_missing_directory_fails(self):
        self.assert_fail(build_fixture(self.tmp, evidence="no/such/cli.ts:1"), "不存在")

    def test_line_out_of_range_fails(self):
        self.assert_fail(build_fixture(self.tmp, evidence="scripts/run.py:999"), "行号越界")

    def test_reverse_line_range_fails(self):
        self.assert_fail(build_fixture(self.tmp, evidence="scripts/multi.py:3-1"), "反向")

    def test_empty_reference_fails(self):
        self.assert_fail(build_fixture(self.tmp, evidence=""), "空引用")

    def test_path_traversal_fails(self):
        (self.tmp / "secret.txt").write_text("secret\n", encoding="utf-8")
        self.assert_fail(build_fixture(self.tmp, evidence="../secret.txt:1"), "路径穿越")

    def test_absolute_path_fails(self):
        absolute = str(self.tmp / "secret.txt")
        self.assert_fail(build_fixture(self.tmp, evidence=f"{absolute}:1"), "绝对路径")
        win_root = self.tmp / "win"
        win_root.mkdir()
        self.assert_fail(build_fixture(win_root, evidence="C:/secret.txt:1"), "绝对路径")

    def test_unreadable_file_fails(self):
        run = build_fixture(self.tmp)
        facts = json.loads((run / "02_audit" / "demo__repo.facts.json").read_text(encoding="utf-8"))
        checker = score.Checker(facts["local_path"])
        with mock.patch.object(checker, "_read_head", side_effect=PermissionError("denied")):
            ok = checker.check_ref("scripts/run.py:1", "test")
        self.assertFalse(ok)
        self.assertIn("无法读取", " ".join(checker.errors))

    def test_readme_cannot_be_runtime_evidence(self):
        verification = [{"id": "V1", "what": "python run.py", "exit": 0, "scope": "local"}]
        self.assert_fail(
            build_fixture(self.tmp, evidence="README.md:1-1", level="E3", verification=verification),
            "README/文档声明只能到 E1",
        )

    def test_readme_explicit_run_log_rejected(self):
        run = build_fixture(self.tmp)
        facts = json.loads((run / "02_audit" / "demo__repo.facts.json").read_text(encoding="utf-8"))
        checker = score.Checker(facts["local_path"])
        ok = checker.check_ref({"path": "README.md", "lines": "1", "kind": "run_log"}, "test")
        self.assertFalse(ok)
        self.assertIn("不能标记为运行", " ".join(checker.errors))

    def test_test_source_is_not_test_pass(self):
        self.assert_fail(
            build_fixture(self.tmp, evidence="tests/test_run.py:1-1", level="E3"),
            "E3 缺少带 scope/exit",
        )

    def test_static_source_is_not_runtime(self):
        self.assert_fail(
            build_fixture(self.tmp, evidence="scripts/run.py:1-1", level="E3"),
            "静态审查最多 E2",
        )

    def test_valid_e3_with_scoped_run_passes(self):
        verification = [{
            "id": "V1", "what": "python scripts/run.py", "command": "python scripts/run.py",
            "exit": 0, "output_excerpt": "ok", "scope": "local", "kind": "run",
        }]
        r = run_score(build_fixture(self.tmp, evidence="scripts/run.py:1-1", level="E3",
                                    verification=verification))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_local_path_fails_closed(self):
        self.assert_fail(build_fixture(self.tmp, include_local_path=False), "facts.local_path 缺失")


if __name__ == "__main__":
    unittest.main(verbosity=2)
