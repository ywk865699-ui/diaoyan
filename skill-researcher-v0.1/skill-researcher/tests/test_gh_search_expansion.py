"""回归测试：gh_search.py 的一跳候选扩展。

只测确定性逻辑，不访问网络：
- README 中的 GitHub 仓库链接提取与去重
- README 链接、同组织仓库、manifest 链接三种来源
- 每个扩展候选都有 discovery_source / discovered_from / discovery_evidence
- 单轮额外候选硬上限 10
- 已存在候选只补来源，不重复计数
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
GH = ROOT / "scripts" / "gh_search.py"
SPEC = importlib.util.spec_from_file_location("sr_gh_search", GH)
gh = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(gh)


class TestDiscoveryExpansion(unittest.TestCase):
    def test_extract_links_dedupes_and_skips_reserved(self):
        text = (
            "See https://github.com/alice/tool and https://github.com/alice/tool/.\n"
            "Also https://github.com/bob/lib/tree/main and https://github.com/topics/agent.\n"
            "Not a repo: https://github.com/features/actions\n"
        )
        links = gh.extract_repo_links(text)
        self.assertEqual([x[0] for x in links], ["alice/tool", "bob/lib"])
        self.assertEqual([x[1] for x in links], [1, 2])

    def test_readme_org_and_manifest_sources(self):
        rows = [{"repo": "seed/base", "query": "q", "desc": "sibling project",
                 "discovery_sources": ["search:q"]}]
        seen = {"seed/base"}
        readme = "See https://github.com/alice/tool and https://github.com/bob/lib.\n"
        org = [
            {"full_name": "seed/sibling", "html_url": "https://github.com/seed/sibling",
             "description": "sibling", "stargazers_count": 3, "forks_count": 0,
             "open_issues_count": 0, "license": {"spdx_id": "MIT"}, "archived": False,
             "size": 1, "default_branch": "main", "topics": [], "language": "Python",
             "pushed_at": "2026-12-01T00:00:00Z", "created_at": "2025-01-01T00:00:00Z"},
        ]
        manifest = "https://github.com/carol/dep\n"

        def fake_fetch(url, max_bytes=262144):
            if url.endswith("/requirements.txt"):
                return 200, manifest
            return 404, ""

        with mock.patch.object(gh, "fetch_readme", return_value=("README.md", readme)), \
             mock.patch.object(gh, "org_repos", return_value=org), \
             mock.patch.object(gh, "fetch_text", side_effect=fake_fetch):
            added, stats = gh.expand_candidates(
                rows, seen, rows, max_added=10, seed_limit=5,
                use_manifests=True, now="2026-12-06T00:00:00+09:00",
            )
        names = [r["repo"] for r in added]
        self.assertEqual(names, ["alice/tool", "bob/lib", "seed/sibling", "carol/dep"])
        for rec in added:
            self.assertTrue(rec["discovery_source"])
            self.assertEqual(rec["discovered_from"], "seed/base")
            self.assertTrue(rec["discovery_evidence"])
            self.assertIn(rec["discovery_source"], rec["discovery_sources"])
            self.assertTrue(rec["expansion"])
        self.assertEqual(stats[0]["readme_links"], 2)
        self.assertEqual(stats[0]["manifest_links"], 1)
        self.assertEqual(stats[0]["added"], 4)

    def test_existing_candidate_only_gets_source(self):
        rows = [{"repo": "seed/base", "query": "q"}, {"repo": "alice/tool", "query": "q"}]
        seen = {"seed/base", "alice/tool"}
        with mock.patch.object(gh, "fetch_readme", return_value=("README.md", "https://github.com/alice/tool\n")), \
             mock.patch.object(gh, "org_repos", return_value=[]):
            added, _ = gh.expand_candidates(
                rows, seen, rows, max_added=10, seed_limit=5, now="2026-12-06T00:00:00+09:00",
            )
        self.assertEqual(added, [])
        self.assertIn("readme_link:seed/base", rows[1]["discovery_sources"])

    def test_expansion_cap_is_ten(self):
        rows = [{"repo": "seed/base", "query": "q"}]
        seen = {"seed/base"}
        links = "\n".join(f"https://github.com/owner{i}/repo{i}" for i in range(20))
        with mock.patch.object(gh, "fetch_readme", return_value=("README.md", links)), \
             mock.patch.object(gh, "org_repos", return_value=[]):
            added, _ = gh.expand_candidates(
                rows, seen, rows, max_added=50, seed_limit=5, now="2026-12-06T00:00:00+09:00",
            )
        self.assertEqual(len(added), 10)
        self.assertEqual(len(rows), 11)


if __name__ == "__main__":
    unittest.main(verbosity=2)
