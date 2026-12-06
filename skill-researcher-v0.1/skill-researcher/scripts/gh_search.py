#!/usr/bin/env python3
"""Search GitHub repositories from several angles, dedupe, and write candidates.jsonl.

Standard library only. No token required, but GITHUB_TOKEN / GH_TOKEN raises the
rate limit from 10 to 30 search requests per minute.

Example:
    python gh_search.py --query "skill evaluation" --query "topic:agent-skill" \
        --min-stars 3 --limit 30 --out 01_candidates.jsonl

    # one-hop expansion from existing search results (max 10 new candidates)
    python gh_search.py --expand-from 01_candidates.jsonl \
        --out 01_candidates.jsonl --expand-seeds 5 --expand-max 10
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

API = "https://api.github.com"
UA = "skill-researcher/0.1"
GITHUB_REPO_RX = re.compile(
    r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)(?=[/#?)\s]|$)",
    re.IGNORECASE,
)
RESERVED_OWNERS = {
    "about", "apps", "collections", "contact", "customer-stories", "events",
    "features", "gov", "issues", "join", "login", "marketplace", "new",
    "notifications", "orgs", "pricing", "readme", "resources", "search",
    "security", "settings", "site", "social-impact", "sponsors", "topics",
    "trending", "users", "welcome",
}
README_NAMES = ("README.md", "README.rst", "README.txt", "readme.md")
STOPWORDS = {
    "the", "and", "for", "with", "from", "this", "that", "your", "you",
    "github", "repo", "repository", "project", "tool", "tools", "app",
    "site", "test", "tests", "docs", "doc", "core", "open", "source",
    "code", "data", "library", "python", "javascript", "typescript",
    "skill", "agent", "workflow", "server", "client", "framework",
}


def token() -> str:
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""


def headers() -> dict[str, str]:
    h = {"Accept": "application/vnd.github+json", "User-Agent": UA}
    t = token()
    if t:
        h["Authorization"] = "Bearer " + t
    return h


def api_get(path: str, params: dict[str, str] | None = None) -> tuple[int, dict, dict]:
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=headers())
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, json.loads(r.read().decode("utf-8")), dict(r.headers)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        return e.code, {"error": body[:400]}, dict(e.headers)
    except Exception as e:  # noqa: BLE001
        return -1, {"error": str(e)}, {}


def fetch_text(url: str, max_bytes: int = 262144) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read(max_bytes).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:  # noqa: BLE001
        return -1, ""


def raw_url(owner: str, repo: str, path: str, branch: str = "HEAD") -> str:
    return (f"https://raw.githubusercontent.com/{urllib.parse.quote(owner)}/"
            f"{urllib.parse.quote(repo)}/{urllib.parse.quote(branch)}/"
            f"{urllib.parse.quote(path)}")


def fetch_readme(owner: str, repo: str, branch: str = "HEAD") -> tuple[str, str]:
    for name in README_NAMES:
        st, text = fetch_text(raw_url(owner, repo, name, branch))
        if st == 200 and text.strip():
            return name, text
    return "", ""


def org_repos(owner: str) -> list[dict]:
    st, data, _ = api_get(
        f"/orgs/{urllib.parse.quote(owner)}/repos",
        {"per_page": "50", "sort": "updated", "type": "public"},
    )
    if st != 200 or not isinstance(data, list):
        # 个人账号没有 /orgs 端点，回退到 /users；失败就明确返回空。
        st, data, _ = api_get(
            f"/users/{urllib.parse.quote(owner)}/repos",
            {"per_page": "50", "sort": "updated", "type": "owner"},
        )
    return data if st == 200 and isinstance(data, list) else []


def extract_repo_links(text: str) -> list[tuple[str, int]]:
    """Extract GitHub repo links from README/manifest text, preserving line numbers."""
    out: list[tuple[str, int]] = []
    seen: set[str] = set()
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in GITHUB_REPO_RX.finditer(line):
            owner, repo = m.group(1), m.group(2).rstrip(".,);]")
            if repo.endswith(".git"):
                repo = repo[:-4]
            if owner.lower() in RESERVED_OWNERS or not owner or not repo:
                continue
            full = f"{owner}/{repo}"
            if full.lower() in seen:
                continue
            seen.add(full.lower())
            out.append((full, lineno))
    return out


def add_source(row: dict, source: str, evidence: str = "") -> None:
    sources = row.setdefault("discovery_sources", [])
    if not sources and row.get("query"):
        sources.append(f"search:{row['query']}")
    if source not in sources:
        sources.append(source)
    if not row.get("discovery_source") and sources:
        row["discovery_source"] = sources[0]
    if evidence and not row.get("discovery_evidence"):
        row["discovery_evidence"] = evidence


def expansion_record(full: str, source: str, seed: str, evidence: str, now: str) -> dict:
    owner, repo = full.split("/", 1)
    return {
        "repo": full,
        "url": f"https://github.com/{full}",
        "desc": "",
        "type_guess": guess_type([], repo, ""),
        "positioning": "",
        "core_features": [],
        "stack": None,
        "topics": [],
        "pushed_at": None,
        "created_at": None,
        "stars": None,
        "forks": None,
        "open_issues": None,
        "license": None,
        "archived": False,
        "size_kb": None,
        "default_branch": None,
        "has_skill_entry": "unknown",
        "match_prelim": "unknown",
        "open_questions": ["扩展候选：需按原流程重新筛选和审查"],
        "query": f"expand:{source}",
        "fetched_at": now,
        "discovery_source": source,
        "discovery_sources": [source],
        "discovered_from": seed,
        "discovery_evidence": evidence,
        "expansion": True,
    }


def org_record(item: dict, owner: str, seed: str, now: str) -> dict:
    rec = to_record(item, f"expand:org:{owner}", now)
    rec.update({
        "discovery_source": f"org:{owner}",
        "discovery_sources": [f"org:{owner}"],
        "discovered_from": seed,
        "discovery_evidence": f"orgs/{owner}/repos",
        "expansion": True,
        "open_questions": ["扩展候选：需按原流程重新筛选和审查"],
    })
    return rec


def _tokens(*parts: object) -> set[str]:
    blob = " ".join(str(p or "") for p in parts).lower()
    return {t for t in re.findall(r"[a-z0-9][a-z0-9_-]{3,}", blob) if t not in STOPWORDS}


def org_repo_relevant(item: dict, seed: dict) -> bool:
    """Cheap relevance gate: same-owner repos must share a meaningful token.

    Owner name is deliberately excluded; otherwise every repo in the same org
    would trivially match.
    """
    seed_name = str(seed.get("repo") or "").split("/")[-1]
    item_name = str(item.get("name") or item.get("full_name") or "").split("/")[-1]
    seed_tokens = _tokens(seed_name, seed.get("desc"), seed.get("query"), seed.get("topics"))
    item_tokens = _tokens(item_name, item.get("description"), item.get("topics"))
    return bool(seed_tokens & item_tokens)


def expand_candidates(
    rows: list[dict],
    seen: set[str],
    seeds: list[dict],
    *,
    max_added: int = 10,
    seed_limit: int = 5,
    use_manifests: bool = False,
    now: str,
) -> tuple[list[dict], list[dict]]:
    """One-hop expansion: README links, same-owner repos, optional manifests.

    Expansion only creates candidates; it never shortlists or scores them.
    Every new/duplicate candidate gets a discovery source record.
    """
    by_repo = {str(r.get("repo", "")).lower(): r for r in rows if r.get("repo")}
    added: list[dict] = []
    stats: list[dict] = []
    max_added = max(0, min(max_added, 10))

    def add_link(full: str, source: str, seed: str, evidence: str) -> bool:
        if len(added) >= max_added:
            return False
        full_l = full.lower()
        if full_l == seed.lower():
            return False
        source = f"{source}:{seed}"
        if full_l in seen:
            if full_l in by_repo:
                add_source(by_repo[full_l], source, evidence)
            return False
        rec = expansion_record(full, source, seed, evidence, now)
        rows.append(rec)
        seen.add(full_l)
        by_repo[full_l] = rec
        added.append(rec)
        return True

    for seed in seeds[:max(0, seed_limit)]:
        seed_full = str(seed.get("repo", "") or "")
        if "/" not in seed_full:
            continue
        owner, repo = seed_full.split("/", 1)
        item_stats = {"seed": seed_full, "readme": "", "readme_links": 0,
                      "org_repos": 0, "manifest_links": 0, "added": 0}
        name, text = fetch_readme(owner, repo, str(seed.get("default_branch") or "HEAD"))
        if text:
            item_stats["readme"] = name
            for linked, lineno in extract_repo_links(text):
                item_stats["readme_links"] += 1
                if add_link(linked, "readme_link", seed_full, f"{name}:{lineno}"):
                    item_stats["added"] += 1
                if len(added) >= max_added:
                    break
        if len(added) >= max_added:
            stats.append(item_stats)
            break

        for item in org_repos(owner):
            item_stats["org_repos"] += 1
            full = str(item.get("full_name", "") or "")
            if not full or full.lower() == seed_full.lower() or item.get("fork"):
                continue
            if not org_repo_relevant(item, seed):
                continue
            if len(added) >= max_added:
                break
            full_l = full.lower()
            if full_l in seen:
                if full_l in by_repo:
                    add_source(by_repo[full_l], f"org:{owner}", f"orgs/{owner}/repos")
                continue
            rec = org_record(item, owner, seed_full, now)
            rows.append(rec)
            seen.add(full_l)
            by_repo[full_l] = rec
            added.append(rec)
            item_stats["added"] += 1
        if len(added) >= max_added:
            stats.append(item_stats)
            break

        if use_manifests:
            for manifest in ("pyproject.toml", "package.json", "requirements.txt"):
                st, text = fetch_text(raw_url(owner, repo, manifest,
                                             str(seed.get("default_branch") or "HEAD")))
                if st != 200 or not text:
                    continue
                for linked, lineno in extract_repo_links(text):
                    item_stats["manifest_links"] += 1
                    if add_link(linked, f"manifest:{manifest}", seed_full, f"{manifest}:{lineno}"):
                        item_stats["added"] += 1
                    if len(added) >= max_added:
                        break
                if len(added) >= max_added:
                    break
        stats.append(item_stats)
        if len(added) >= max_added:
            break
    return added, stats


def rate_limit() -> dict:
    st, data, _ = api_get("/rate_limit")
    if st != 200:
        return {}
    return data.get("resources", {})


def build_query(base: str, args: argparse.Namespace) -> str:
    q = base.strip()
    low = q.lower()
    if args.min_stars and "stars:" not in low:
        q += f" stars:>={args.min_stars}"
    if args.pushed_after and "pushed:" not in low:
        q += f" pushed:>{args.pushed_after}"
    if args.language and "language:" not in low:
        q += f" language:{args.language}"
    if args.exclude_archived and "archived:" not in low:
        q += " archived:false"
    return q


def guess_type(topics: list[str], name: str, desc: str) -> str:
    blob = " ".join(topics).lower() + " " + name.lower() + " " + (desc or "").lower()
    if "mcp" in blob:
        return "mcp"
    if "skill" in blob:
        return "skill"
    if "agent" in blob:
        return "agent"
    if "workflow" in blob:
        return "workflow"
    if "benchmark" in blob or "evaluation" in blob or "eval" in blob:
        return "benchmark"
    return "unknown"


def to_record(item: dict, query: str, now: str) -> dict:
    lic = item.get("license") or {}
    return {
        "repo": item.get("full_name"),
        "url": item.get("html_url"),
        "desc": (item.get("description") or "").strip(),
        "type_guess": guess_type(item.get("topics") or [], item.get("name") or "", item.get("description") or ""),
        "positioning": "",
        "core_features": [],
        "stack": item.get("language"),
        "topics": item.get("topics") or [],
        "pushed_at": item.get("pushed_at"),
        "created_at": item.get("created_at"),
        "stars": item.get("stargazers_count"),
        "forks": item.get("forks_count"),
        "open_issues": item.get("open_issues_count"),
        "license": lic.get("spdx_id") or lic.get("name"),
        "archived": item.get("archived", False),
        "size_kb": item.get("size"),
        "default_branch": item.get("default_branch"),
        "has_skill_entry": "unknown",
        "match_prelim": "unknown",
        "open_questions": [],
        "query": query,
        "fetched_at": now,
        "discovery_source": f"search:{query}",
        "discovery_sources": [f"search:{query}"],
        "discovered_from": "",
        "discovery_evidence": "",
        "expansion": False,
    }


def load_existing(path: str) -> tuple[list[dict], set[str]]:
    rows: list[dict] = []
    seen: set[str] = set()
    if not os.path.exists(path):
        return rows, seen
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            rows.append(obj)
            if obj.get("repo"):
                seen.add(obj["repo"].lower())
            if not obj.get("discovery_source") and obj.get("query"):
                obj["discovery_source"] = f"search:{obj['query']}"
                obj.setdefault("discovery_sources", [obj["discovery_source"]])
    return rows, seen


def main() -> int:
    ap = argparse.ArgumentParser(description="Multi-angle GitHub repository search -> candidates.jsonl")
    ap.add_argument("--query", action="append", default=[], help="search query; repeatable")
    ap.add_argument("--limit", type=int, default=30, help="max results taken per query (default 30)")
    ap.add_argument("--min-stars", type=int, default=0)
    ap.add_argument("--pushed-after", default="", help="YYYY-MM-DD")
    ap.add_argument("--language", default="")
    ap.add_argument("--sort", default="stars", choices=["stars", "forks", "updated", "best-match"])
    ap.add_argument("--exclude-archived", action="store_true", default=True)
    ap.add_argument("--out", default="01_candidates.jsonl")
    ap.add_argument("--log", default="", help="search log json path; default alongside --out")
    ap.add_argument("--sleep", type=float, default=0.0, help="base seconds between queries (auto if 0)")
    ap.add_argument("--expand", action="store_true",
                    help="one-hop expand from README links, same-owner repos, optional manifests")
    ap.add_argument("--expand-from", default="",
                    help="existing candidates.jsonl used as expansion seeds (implies --expand)")
    ap.add_argument("--expand-max", type=int, default=10,
                    help="max additional candidates from expansion (hard cap 10)")
    ap.add_argument("--expand-seeds", type=int, default=5,
                    help="max seed repos to expand (default 5)")
    ap.add_argument("--expand-manifests", action="store_true",
                    help="also scan pyproject/package/requirements for GitHub links")
    args = ap.parse_args()
    if not args.query and not args.expand_from:
        ap.error("至少提供 --query 或 --expand-from")
    if args.expand_from:
        args.expand = True

    has_token = bool(token())
    auto_sleep = 6.5 if not has_token else 2.2
    sleep_s = args.sleep or auto_sleep
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

    rl = rate_limit()
    if rl:
        s = rl.get("search", {})
        print(f"[quota] search {s.get('remaining')}/{s.get('limit')}  core "
              f"{rl.get('core', {}).get('remaining')}/{rl.get('core', {}).get('limit')}  token={'yes' if has_token else 'no'}")

    rows, seen = load_existing(args.out)
    by_repo = {str(r.get("repo", "")).lower(): r for r in rows if r.get("repo")}
    seed_rows = rows
    if args.expand_from:
        seed_rows, _ = load_existing(args.expand_from)
    added = 0
    log: list[dict] = []

    for i, base in enumerate(args.query):
        q = build_query(base, args)
        if i and sleep_s:
            time.sleep(sleep_s)
        params = {"q": q, "per_page": str(min(args.limit, 100)), "order": "desc"}
        if args.sort != "best-match":
            params["sort"] = args.sort

        st, data, hdrs = api_get("/search/repositories", params)
        if st == 403 or st == 429:
            reset = hdrs.get("X-RateLimit-Reset") or hdrs.get("x-ratelimit-reset")
            wait = 60
            if reset and reset.isdigit():
                wait = max(5, int(reset) - int(time.time()) + 2)
            print(f"[warn] rate limited on '{q}', waiting {wait}s")
            time.sleep(min(wait, 120))
            st, data, hdrs = api_get("/search/repositories", params)

        if st != 200:
            msg = data.get("error", "")[:200] if isinstance(data, dict) else ""
            print(f"[fail] {q} -> HTTP {st} {msg}")
            log.append({"query": q, "at": now, "status": st, "error": msg, "returned": 0, "taken": 0})
            continue

        items = data.get("items", []) or []
        taken = 0
        for item in items:
            full = (item.get("full_name") or "").lower()
            if not full:
                continue
            if full in seen:
                if full in by_repo:
                    add_source(by_repo[full], f"search:{q}")
                continue
            seen.add(full)
            rec = to_record(item, q, now)
            rows.append(rec)
            by_repo[full] = rec
            added += 1
            taken += 1
            if taken >= args.limit:
                break
        log.append({"query": q, "at": now, "status": 200,
                    "total_count": data.get("total_count"), "returned": len(items), "taken": taken})
        print(f"[ok] {q}  total={data.get('total_count')}  returned={len(items)}  new={taken}")

    expanded: list[dict] = []
    expansion_stats: list[dict] = []
    if args.expand and seed_rows:
        expanded, expansion_stats = expand_candidates(
            rows, seen, seed_rows,
            max_added=max(0, min(args.expand_max, 10)),
            seed_limit=max(0, args.expand_seeds),
            use_manifests=args.expand_manifests,
            now=now,
        )
        print(f"[expand] seeds={min(len(seed_rows), max(0, args.expand_seeds))} "
              f"added={len(expanded)} (hard cap {max(0, min(args.expand_max, 10))})")

    with open(args.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    log_path = args.log or os.path.join(os.path.dirname(os.path.abspath(args.out)), "01_search_log.json")
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump({
            "generated_at": now,
            "has_token": has_token,
            "queries": log,
            "total_candidates": len(rows),
            "added_this_run": added,
            "expansion": {
                "enabled": bool(args.expand),
                "seed_limit": max(0, args.expand_seeds),
                "max_added": max(0, min(args.expand_max, 10)),
                "added": len(expanded),
                "candidates": [r.get("repo") for r in expanded],
                "seeds": expansion_stats,
            },
        }, f, ensure_ascii=False, indent=2)

    print(f"[done] candidates={len(rows)} (+{added} search, +{len(expanded)} expansion) -> {args.out}")
    print(f"[done] log -> {log_path}")
    rl = rate_limit()
    if rl:
        s = rl.get("search", {})
        print(f"[quota] remaining search {s.get('remaining')}/{s.get('limit')}")
    return 0 if added or rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
