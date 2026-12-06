import json
import os
from collections import Counter, OrderedDict

RUN = r"D:\Temp\bench01\run"
RAW = os.path.join(RUN, "search_raw")
OUT = r"D:\Temp\sr_publish\diaoyan\skill-researcher-v0.1\runs\benchmark-01"

with open(os.path.join(RUN, "candidate_raw.json"), encoding="utf-8") as f:
    cand = json.load(f)
with open(os.path.join(RUN, "搜索日志.jsonl"), encoding="utf-8") as f:
    logs = [json.loads(line) for line in f if line.strip()]
log_by_qid = {x["qid"]: x for x in logs}

# The log order is the execution order; raw file names are lexicographic.
# pool.py itself iterates sorted(glob(...)), so use that order for first-seen.
qids = sorted(os.path.splitext(os.path.basename(p))[0] for p in
              __import__("glob").glob(os.path.join(RAW, "*.json")))

seen = set()
occurrences = []
per_query = []
strategy = OrderedDict()
cumulative = 0
for qid in qids:
    with open(os.path.join(RAW, qid + ".json"), encoding="utf-8") as f:
        d = json.load(f)
    items = d.get("items", [])
    log = log_by_qid.get(qid, {})
    first = dup = 0
    for it in items:
        rid = str(it["id"])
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
            "full_name": it.get("full_name"),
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
        "api_total_count": d.get("total_count"),
        "api_returned": len(items),
        "logged_taken": log.get("taken"),
        "processed": len(items),
        "first_seen": first,
        "duplicates": dup,
        "cumulative_unique": cumulative,
    }
    per_query.append(rec)
    s = strategy.setdefault(sid, {"strategy": sid, "queries": 0, "api_returned": 0,
                                  "logged_taken": 0, "processed": 0,
                                  "first_seen": 0, "duplicates": 0})
    s["queries"] += 1
    s["api_returned"] += rec["api_returned"]
    s["logged_taken"] += rec["logged_taken"] or 0
    s["processed"] += rec["processed"]
    s["first_seen"] += rec["first_seen"]
    s["duplicates"] += rec["duplicates"]

# Canonical name is the first occurrence's full_name.
canon = {}
for o in occurrences:
    canon.setdefault(o["repo_id"], o["full_name"])
for o in occurrences:
    o["canonical_full_name"] = canon[o["repo_id"]]
    o["is_alias"] = o["full_name"] != o["canonical_full_name"]

# Join tier data by current repo name.
tiers = json.load(open(os.path.join(OUT, "tiers.json"), encoding="utf-8"))
tier_by_repo = {x["repo"]: x for x in tiers["items"]}
missing = [x["repo"] for x in cand["items"] if x["repo"] not in tier_by_repo]
if missing:
    raise SystemExit("tier join missing: %r" % missing[:5])

pool = []
for x in cand["items"]:
    t = tier_by_repo[x["repo"]]
    pool.append({
        "repo_id": x["id"],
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

status_counts = Counter(x["status"] for x in cand["items"])
tier_counts = Counter(x["tier"] for x in pool)
cand_items = [x for x in cand["items"] if x["status"] == "candidate"]
license_counts = Counter((x.get("license") or "None") for x in cand_items)

returned_sum = sum(q["api_returned"] for q in per_query)
taken_sum = sum(q["logged_taken"] or 0 for q in per_query)
processed_sum = sum(q["processed"] for q in per_query)
first_sum = sum(q["first_seen"] for q in per_query)
dup_sum = sum(q["duplicates"] for q in per_query)
total_count_sum = sum((q["api_total_count"] or 0) for q in per_query)

out = {
    "generated_at": "2026-12-06T00:00:00+08:00",
    "source": {
        "search_raw": "raw/search_raw/*.json (38 files)",
        "search_log": "raw/search_log.jsonl (38 records)",
        "candidate_raw": "raw/candidate_raw.json",
        "tiers": "tiers.json",
        "recompute_script": "raw/scripts/recompute_stats.py",
    },
    "definitions": {
        "api_total_count": "GitHub Search API total_count: total hits reported by GitHub for one query; not the number of fetched items, and duplicated across queries.",
        "api_returned": "len(response.items) for one query; capped by per_page=30 in search*.py.",
        "logged_taken": "min(len(items),20) written by search*.py. It is a human-inspection display cap only; it is NOT the number of items entering the candidate pipeline.",
        "processed": "Items actually iterated by pool.py. pool.py loops over all response.items; therefore processed == api_returned for every query.",
        "unique": "Distinct GitHub repository id across all 571 returned items after cross-query dedup.",
        "candidate": "Unique repositories remaining after pool.py prefilter exclusions.",
    },
    "totals": {
        "queries": len(per_query),
        "http_200": sum(1 for q in per_query if q["http_status"] == 200),
        "http_error": sum(1 for q in per_query if q["http_status"] != 200),
        "api_total_count_sum": total_count_sum,
        "api_returned_sum": returned_sum,
        "logged_taken_sum": taken_sum,
        "processed_sum": processed_sum,
        "duplicates_removed": dup_sum,
        "unique_repos": len(seen),
        "prefilter_excluded": len(cand["items"]) - len(cand_items),
        "candidate": len(cand_items),
        "tiers": {k: tier_counts.get(k, 0) for k in ["S", "A", "B", "C", "D"]},
    },
    "consistency": {
        "returned_minus_unique": returned_sum - len(seen),
        "returned_equals_processed": returned_sum == processed_sum,
        "taken_is_not_processed": taken_sum != processed_sum,
        "unique_claimed": cand.get("unique"),
        "unique_recomputed": len(seen),
        "unique_match": cand.get("unique") == len(seen),
        "candidate_claimed": len(cand_items),
        "tier_sum": sum(tier_counts.values()),
        "tier_sum_equals_unique": sum(tier_counts.values()) == len(seen),
    },
    "per_query": per_query,
    "per_strategy": list(strategy.values()),
    "prefilter_breakdown": dict(sorted(status_counts.items())),
    "candidate_quality": {
        "candidate": len(cand_items),
        "stale": sum(1 for x in cand_items if x.get("stale")),
        "low_stars": sum(1 for x in cand_items if x.get("low_stars")),
        "forks": sum(1 for x in cand_items if x.get("fork")),
        "licenses": dict(sorted(license_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
    },
    "dedup": {
        "method": "GitHub repo id; first occurrence in sorted qid order (same order as pool.py's sorted(glob)).",
        "raw_occurrences": len(occurrences),
        "unique": len(seen),
        "occurrences": occurrences,
    },
    "pool_output": "候选项目池_修正.json",
}

with open(os.path.join(OUT, "搜索统计复算.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

with open(os.path.join(OUT, "候选项目池_修正.json"), "w", encoding="utf-8") as f:
    json.dump({
        "generated_at": out["generated_at"],
        "source": "raw/candidate_raw.json + tiers.json; repo_id/aliases/fork/archived/source_queries are copied verbatim from candidate_raw.json",
        "total_unique": len(pool),
        "candidate": len(cand_items),
        "tiers": out["totals"]["tiers"],
        "items": pool,
    }, f, ensure_ascii=False, indent=1)

print(json.dumps({k: out[k] for k in ["totals", "consistency"]}, ensure_ascii=False, indent=1))
print("pool", len(pool), "candidate", len(cand_items), "tiers", dict(tier_counts))
