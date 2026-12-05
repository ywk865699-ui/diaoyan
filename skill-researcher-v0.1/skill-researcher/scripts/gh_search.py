#!/usr/bin/env python3
"""Search GitHub repositories from several angles, dedupe, and write candidates.jsonl.

Standard library only. No token required, but GITHUB_TOKEN / GH_TOKEN raises the
rate limit from 10 to 30 search requests per minute.

Example:
    python gh_search.py --query "skill evaluation" --query "topic:agent-skill" \
        --min-stars 3 --limit 30 --out 01_candidates.jsonl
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
    return rows, seen


def main() -> int:
    ap = argparse.ArgumentParser(description="Multi-angle GitHub repository search -> candidates.jsonl")
    ap.add_argument("--query", action="append", required=True, help="search query; repeatable")
    ap.add_argument("--limit", type=int, default=30, help="max results taken per query (default 30)")
    ap.add_argument("--min-stars", type=int, default=0)
    ap.add_argument("--pushed-after", default="", help="YYYY-MM-DD")
    ap.add_argument("--language", default="")
    ap.add_argument("--sort", default="stars", choices=["stars", "forks", "updated", "best-match"])
    ap.add_argument("--exclude-archived", action="store_true", default=True)
    ap.add_argument("--out", default="01_candidates.jsonl")
    ap.add_argument("--log", default="", help="search log json path; default alongside --out")
    ap.add_argument("--sleep", type=float, default=0.0, help="base seconds between queries (auto if 0)")
    args = ap.parse_args()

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
            if not full or full in seen:
                continue
            seen.add(full)
            rec = to_record(item, q, now)
            rows.append(rec)
            added += 1
            taken += 1
            if taken >= args.limit:
                break
        log.append({"query": q, "at": now, "status": 200,
                    "total_count": data.get("total_count"), "returned": len(items), "taken": taken})
        print(f"[ok] {q}  total={data.get('total_count')}  returned={len(items)}  new={taken}")

    with open(args.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    log_path = args.log or os.path.join(os.path.dirname(os.path.abspath(args.out)), "01_search_log.json")
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump({"generated_at": now, "has_token": has_token, "queries": log,
                   "total_candidates": len(rows), "added_this_run": added}, f, ensure_ascii=False, indent=2)

    print(f"[done] candidates={len(rows)} (+{added}) -> {args.out}")
    print(f"[done] log -> {log_path}")
    rl = rate_limit()
    if rl:
        s = rl.get("search", {})
        print(f"[quota] remaining search {s.get('remaining')}/{s.get('limit')}")
    return 0 if added or rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
