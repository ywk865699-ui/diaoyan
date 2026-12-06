#!/usr/bin/env python3
"""Recompute Benchmark-01 search statistics from archived raw responses.

No network access. Reads search_raw/*.json, search_log.jsonl,
candidate_raw.json, and tiers.json; prints a JSON summary.

Usage:
    python verify_raw.py --raw-dir raw --tiers ../tiers.json
"""
import argparse
import glob
import json
import os
from collections import Counter


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default="raw")
    ap.add_argument("--tiers", default="tiers.json")
    args = ap.parse_args()

    raw = os.path.abspath(args.raw_dir)
    with open(os.path.join(raw, "candidate_raw.json"), encoding="utf-8") as f:
        cand = json.load(f)
    with open(os.path.join(raw, "search_log.jsonl"), encoding="utf-8") as f:
        logs = [json.loads(x) for x in f if x.strip()]
    log_by_qid = {x["qid"]: x for x in logs}
    with open(args.tiers, encoding="utf-8") as f:
        tiers = json.load(f)

    qids = sorted(os.path.splitext(os.path.basename(p))[0]
                  for p in glob.glob(os.path.join(raw, "search_raw", "*.json")))
    seen = set()
    per_query = []
    first_total = dup_total = 0
    for qid in qids:
        with open(os.path.join(raw, "search_raw", qid + ".json"), encoding="utf-8") as f:
            d = json.load(f)
        items = d.get("items", [])
        first = dup = 0
        for it in items:
            rid = str(it["id"])
            if rid not in seen:
                seen.add(rid)
                first += 1
            else:
                dup += 1
        first_total += first
        dup_total += dup
        per_query.append({
            "qid": qid,
            "api_total_count": d.get("total_count"),
            "api_returned": len(items),
            "logged_taken": (log_by_qid.get(qid) or {}).get("taken"),
            "processed": len(items),
            "first_seen": first,
            "duplicates": dup,
        })

    tier_counts = Counter(x.get("tier") for x in tiers.get("items", []))
    status_counts = Counter(x.get("status") for x in cand.get("items", []))
    cand_count = status_counts.get("candidate", 0)
    returned = sum(x["api_returned"] for x in per_query)
    taken = sum((x["logged_taken"] or 0) for x in per_query)
    result = {
        "queries": len(per_query),
        "api_total_count_sum": sum((x["api_total_count"] or 0) for x in per_query),
        "api_returned_sum": returned,
        "logged_taken_sum": taken,
        "processed_sum": sum(x["processed"] for x in per_query),
        "first_seen_sum": first_total,
        "duplicates_removed": dup_total,
        "unique_repos": len(seen),
        "prefilter_excluded": len(cand.get("items", [])) - cand_count,
        "candidate": cand_count,
        "tiers": {k: tier_counts.get(k, 0) for k in ["S", "A", "B", "C", "D"]},
        "prefilter_breakdown": dict(sorted(status_counts.items())),
        "per_query": per_query,
    }
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
