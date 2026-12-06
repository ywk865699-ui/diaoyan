#!/usr/bin/env python3
"""Recompute Benchmark-01 search statistics from the archived raw responses.

The script is location-independent: by default it reads files next to itself
(``raw/search_raw``, ``raw/search_log.jsonl``, ``raw/candidate_raw.json`` and
``raw/tiers.json``) and writes the two benchmark-level JSON deliverables.

Definitions are deliberately explicit:

* api_returned = len(response["items"]) for one query, capped by per_page=30.
* logged_taken = search*.py's min(len(items), 20), a display cap only.
* processed = every item iterated by pool.py; pool.py iterates all items,
  so processed == api_returned for each query.
* unique = distinct GitHub repository id across all returned items.
* candidate = unique repositories left after pool.py prefilter.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, OrderedDict
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve()
DEFAULT_RAW = SCRIPT.parent.parent
DEFAULT_BENCH = DEFAULT_RAW.parent


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW,
                        help="directory containing search_raw/, search_log.jsonl, candidate_raw.json, tiers.json")
    parser.add_argument("--bench-dir", type=Path, default=DEFAULT_BENCH,
                        help="Benchmark-01 directory; outputs default here")
    parser.add_argument("--out-json", type=Path,
                        help="default: <bench-dir>/搜索统计复算.json")
    parser.add_argument("--out-pool", type=Path,
                        help="default: <bench-dir>/候选项目池_修正.json")
    args = parser.parse_args()

    raw_dir = args.raw_dir.resolve()
    bench_dir = args.bench_dir.resolve()
    out_json = (args.out_json or bench_dir / "搜索统计复算.json").resolve()
    out_pool = (args.out_pool or bench_dir / "候选项目池_修正.json").resolve()

    raw_files = sorted((raw_dir / "search_raw").glob("*.json"))
    if not raw_files:
        raise SystemExit(f"missing search_raw/*.json under {raw_dir / 'search_raw'}")
    log_path = raw_dir / "search_log.jsonl"
    cand_path = raw_dir / "candidate_raw.json"
    tiers_path = raw_dir / "tiers.json"
    for p in (log_path, cand_path, tiers_path):
        if not p.is_file():
            raise SystemExit(f"missing required raw file: {p}")

    logs = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    log_by_qid = {x["qid"]: x for x in logs}
    cand = load_json(cand_path)
    tiers = load_json(tiers_path)

    qids = [p.stem for p in raw_files]
    if len(qids) != len(set(qids)):
        raise SystemExit("duplicate qid in search_raw filenames")
    if set(qids) != set(log_by_qid):
        raise SystemExit(
            "qid mismatch between search_raw and search_log: "
            f"raw_only={sorted(set(qids) - set(log_by_qid))} log_only={sorted(set(log_by_qid) - set(qids))}"
        )

    seen: set[str] = set()
    occurrences: list[dict] = []
    per_query: list[dict] = []
    strategy: OrderedDict[str, dict] = OrderedDict()
    cumulative = 0
    for qid in qids:
        data = load_json(raw_dir / "search_raw" / f"{qid}.json")
        if "items" not in data or "total_count" not in data:
            raise SystemExit(f"{qid}: raw response lacks items/total_count")
        items = data.get("items") or []
        log = log_by_qid[qid]
        returned = len(items)
        logged_taken = int(log.get("taken", 0))
        taken_cap = min(returned, 20)
        first = dup = 0
        for item in items:
            rid = str(item["id"])
            is_first = rid not in seen
            if is_first:
                seen.add(rid)
                first += 1
                cumulative += 1
            else:
                dup += 1
            occurrences.append({
                "qid": qid,
                "repo_id": rid,
                "full_name": item.get("full_name"),
                "canonical_full_name": None,
                "is_first": is_first,
                "is_duplicate": not is_first,
            })
        sid = qid.split("-")[0]
        rec = {
            "qid": qid,
            "strategy": sid,
            "query": log.get("query"),
            "time": log.get("time"),
            "http_status": log.get("status"),
            "api_total_count": data.get("total_count"),
            "api_returned": returned,
            "logged_taken": logged_taken,
            "taken_cap_min20": taken_cap,
            "taken_matches_cap": logged_taken == taken_cap,
            "processed": returned,
            "first_seen": first,
            "duplicates": dup,
            "cumulative_unique": cumulative,
        }
        per_query.append(rec)
        s = strategy.setdefault(sid, {
            "strategy": sid, "queries": 0, "api_returned": 0,
            "logged_taken": 0, "processed": 0, "first_seen": 0, "duplicates": 0,
        })
        s["queries"] += 1
        s["api_returned"] += rec["api_returned"]
        s["logged_taken"] += rec["logged_taken"]
        s["processed"] += rec["processed"]
        s["first_seen"] += rec["first_seen"]
        s["duplicates"] += rec["duplicates"]

    canon: dict[str, str] = {}
    for o in occurrences:
        canon.setdefault(o["repo_id"], o["full_name"])
    for o in occurrences:
        o["canonical_full_name"] = canon[o["repo_id"]]
        o["is_alias"] = o["full_name"] != o["canonical_full_name"]

    cand_items = cand.get("items") or []
    raw_ids = {o["repo_id"] for o in occurrences}
    cand_ids = {str(x["id"]) for x in cand_items}
    if raw_ids != cand_ids:
        raise SystemExit(
            "candidate_raw id set does not match raw response id set: "
            f"raw_only={sorted(raw_ids - cand_ids)[:5]} cand_only={sorted(cand_ids - raw_ids)[:5]}"
        )
    if len(cand_items) != len(cand_ids):
        raise SystemExit("candidate_raw contains duplicate repo ids")

    tier_by_repo = {x["repo"]: x for x in (tiers.get("items") or [])}
    missing = [x["repo"] for x in cand_items if x["repo"] not in tier_by_repo]
    if missing:
        raise SystemExit(f"tier join missing: {missing[:5]}")

    pool: list[dict] = []
    for x in cand_items:
        t = tier_by_repo[x["repo"]]
        pool.append({
            "repo_id": str(x["id"]),
            "full_name": x["repo"],
            "aliases": x.get("aliases", []),
            "url": x.get("url"),
            "fork": bool(x.get("fork")),
            "archived": bool(x.get("archived")),
            "source_queries": x.get("queries", []),
            "first_query": (x.get("queries") or [None])[0],
            "occurrence_count": len(x.get("queries", [])),
            "status": x.get("status"),
            "reason": x.get("reason", ""),
            "tier": t.get("tier"),
            "tier_basis": t.get("tier_basis"),
            "stars": x.get("stars"),
            "license": x.get("license"),
            "pushed_at": x.get("pushed_at"),
            "months_since_push": x.get("months_since_push"),
            "stale": x.get("stale"),
            "low_stars": x.get("low_stars"),
            "language": x.get("language"),
            "topics": x.get("topics", []),
        })

    status_counts = Counter(x["status"] for x in cand_items)
    tier_counts = Counter(x["tier"] for x in pool)
    candidates = [x for x in cand_items if x["status"] == "candidate"]
    license_counts = Counter((x.get("license") or "None") for x in candidates)

    returned_sum = sum(q["api_returned"] for q in per_query)
    taken_sum = sum(q["logged_taken"] for q in per_query)
    processed_sum = sum(q["processed"] for q in per_query)
    first_sum = sum(q["first_seen"] for q in per_query)
    dup_sum = sum(q["duplicates"] for q in per_query)
    total_count_sum = sum((q["api_total_count"] or 0) for q in per_query)
    excluded = len(cand_items) - len(candidates)

    source_files = {
        "search_raw": {
            p.stem: {"path": str(p.relative_to(raw_dir)).replace("\\", "/"), "sha256": sha256(p)}
            for p in raw_files
        },
        "search_log": {"path": "search_log.jsonl", "sha256": sha256(log_path)},
        "candidate_raw": {"path": "candidate_raw.json", "sha256": sha256(cand_path)},
        "tiers": {"path": "tiers.json", "sha256": sha256(tiers_path)},
    }

    out = {
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "source": {
            "search_raw": "raw/search_raw/*.json (38 files; one file per qid)",
            "search_log": "raw/search_log.jsonl (38 records; taken/status/time)",
            "candidate_raw": "raw/candidate_raw.json (499 unique repos; status/aliases/queries)",
            "tiers": "raw/tiers.json (499 tiers; same content as benchmark/tiers.json)",
            "recompute_script": "raw/scripts/recompute_stats.py",
            "source_hashes": source_files,
        },
        "definitions": {
            "api_total_count": "GitHub Search API total_count: total hits reported by GitHub for one query; not the number of fetched items, and duplicated across queries.",
            "api_returned": "len(response.items) for one query; capped by per_page=30 in search*.py.",
            "logged_taken": "min(len(items),20) written by search*.py. It is a human-inspection display cap only; it is NOT the number of items entering the candidate pipeline.",
            "processed": "Items actually iterated by pool.py. pool.py loops over every response item, so processed == api_returned for every query.",
            "unique": "Distinct GitHub repository id across all 571 returned items after cross-query dedup.",
            "prefilter_excluded": "Unique repositories excluded by pool.py before the candidate pool: archived/domain/list/nodesc/old.",
            "candidate": "Unique repositories remaining after pool.py prefilter exclusions.",
            "tiers": "Tier labels in raw/tiers.json, covering all 499 unique repositories; not only the 398 candidates.",
        },
        "totals": {
            "queries": len(per_query),
            "http_200": sum(1 for q in per_query if q["http_status"] == 200),
            "http_error": sum(1 for q in per_query if q["http_status"] != 200),
            "api_total_count_sum": total_count_sum,
            "api_returned_sum": returned_sum,
            "logged_taken_sum": taken_sum,
            "processed_sum": processed_sum,
            "first_seen_sum": first_sum,
            "duplicates_removed": dup_sum,
            "unique_repos": len(seen),
            "prefilter_excluded": excluded,
            "candidate": len(candidates),
            "tiers": {k: tier_counts.get(k, 0) for k in ["S", "A", "B", "C", "D"]},
        },
        "consistency": {
            "returned_minus_unique": returned_sum - len(seen),
            "returned_minus_unique_equals_duplicates": returned_sum - len(seen) == dup_sum,
            "processed_equals_returned": processed_sum == returned_sum,
            "taken_is_not_processed": taken_sum != processed_sum,
            "taken_matches_min20_all_queries": all(q["taken_matches_cap"] for q in per_query),
            "taken_mismatch_qids": [q["qid"] for q in per_query if not q["taken_matches_cap"]],
            "unique_claimed": cand.get("unique"),
            "unique_recomputed": len(seen),
            "unique_match": cand.get("unique") == len(seen),
            "candidate_claimed": len(candidates),
            "candidate_equals_unique_minus_excluded": len(seen) - excluded == len(candidates),
            "tier_sum": sum(tier_counts.values()),
            "tier_sum_equals_unique": sum(tier_counts.values()) == len(seen),
            "status_sum_equals_unique": sum(status_counts.values()) == len(seen),
            "per_strategy_returned_sum": sum(x["api_returned"] for x in strategy.values()),
            "per_strategy_taken_sum": sum(x["logged_taken"] for x in strategy.values()),
            "per_strategy_processed_sum": sum(x["processed"] for x in strategy.values()),
            "per_strategy_first_seen_sum": sum(x["first_seen"] for x in strategy.values()),
            "per_strategy_duplicates_sum": sum(x["duplicates"] for x in strategy.values()),
        },
        "per_query": per_query,
        "per_strategy": list(strategy.values()),
        "prefilter_breakdown": dict(sorted(status_counts.items())),
        "prefilter_excluded_total": excluded,
        "candidate_quality": {
            "candidate": len(candidates),
            "stale": sum(1 for x in candidates if x.get("stale")),
            "low_stars": sum(1 for x in candidates if x.get("low_stars")),
            "forks": sum(1 for x in candidates if x.get("fork")),
            "licenses": dict(sorted(license_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        },
        "tiers": {
            "scope": "all 499 unique repositories in raw/tiers.json",
            "counts": {k: tier_counts.get(k, 0) for k in ["S", "A", "B", "C", "D"]},
        },
        "dedup": {
            "method": "GitHub repository id; first occurrence in sorted qid order (same order as pool.py's sorted(glob)).",
            "raw_occurrences": len(occurrences),
            "unique": len(seen),
            "occurrences": occurrences,
        },
        "pool_output": str(out_pool.name),
    }

    out_json.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    out_pool.write_text(json.dumps({
        "generated_at": out["generated_at"],
        "source": "raw/candidate_raw.json + raw/tiers.json; repo_id/aliases/fork/archived/source_queries are copied verbatim from candidate_raw.json",
        "total_unique": len(pool),
        "candidate": len(candidates),
        "tiers": out["totals"]["tiers"],
        "items": pool,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ["totals", "consistency"]}, ensure_ascii=False, indent=1))
    print("pool", len(pool), "candidate", len(candidates), "tiers", dict(tier_counts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
