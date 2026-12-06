# -*- coding: utf-8 -*-
import json
raw = json.load(open(r"D:\Temp\bench01\run\candidate_raw.json", encoding="utf-8"))
tiers = {x["repo"]: x for x in json.load(open(r"D:\Temp\bench01\run\benchmark-01\tiers.json", encoding="utf-8"))["items"]}
out = []
for it in raw["items"]:
    t = tiers[it["repo"]]
    out.append({
        "name": it["repo"].split("/")[-1],
        "repo": it["repo"],
        "url": it["url"],
        "type": it.get("type_guess"),
        "description": it.get("desc"),
        "core_capabilities": t["capability_hits"],
        "stack": {"language": it.get("language"), "topics": it.get("topics") or []},
        "pushed_at": it.get("pushed_at"),
        "months_since_push": it.get("months_since_push"),
        "license": it.get("license"),
        "maintained": (it.get("months_since_push") is not None and it["months_since_push"] <= 6),
        "stars": it.get("stars"),
        "archived": it.get("archived"),
        "fork": it.get("fork"),
        "relation": "候选" if it["status"] == "candidate" else "预筛排除",
        "exclusion_reason": it.get("reason") if it["status"] != "candidate" else None,
        "tier": t["tier"],
        "tier_basis": t["tier_basis"],
        "deep_reviewed": t["deep_reviewed"],
        "matched_queries": it.get("queries") or [],
        "aliases": it.get("aliases") or [],
    })
payload = {
    "generated_at": raw["generated_at"],
    "unique_total": len(out),
    "status_counts": {"candidate": sum(1 for x in out if x["relation"] == "候选"),
                      "excluded": sum(1 for x in out if x["relation"] != "候选")},
    "tier_counts": {t: sum(1 for x in out if x["tier"] == t) for t in "SABCD"},
    "method_note": "tier 为分诊结果：S=已源码深审；A=人工高相关待核验；B/C/D=元数据关键词+维护/许可门槛。star 不参与定级。",
    "items": out,
}
json.dump(payload, open(r"D:\Temp\bench01\run\benchmark-01\候选项目池.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), payload["tier_counts"])
