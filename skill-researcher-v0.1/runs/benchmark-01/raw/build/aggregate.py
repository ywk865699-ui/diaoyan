# -*- coding: utf-8 -*-
import json, os, glob

RUN = r"D:\Temp\bench01\run\benchmark-01"
CAP = {"E0": 0.20, "E1": 0.50, "E2": 0.90, "E3": 1.00}
MAX = {"D1": 15, "D2": 15, "D3": 15, "D4": 15, "D5": 15, "D6": 10, "D7": 10, "D8": 5}

rows = []
# evidence ledger
ledger = open(os.path.join(RUN, "源码证据台账.jsonl"), "w", encoding="utf-8")
for sp in sorted(glob.glob(os.path.join(RUN, "scores", "*.json"))):
    slug = os.path.splitext(os.path.basename(sp))[0]
    s = json.load(open(sp, encoding="utf-8"))
    rv = json.load(open(os.path.join(RUN, "02_audit", slug + ".review.json"), encoding="utf-8"))
    facts = json.load(open(os.path.join(RUN, "02_audit", slug + ".facts.json"), encoding="utf-8"))
    den = sum(h["weight"] for h in s["criteria_hits"])
    num = sum(h["weight"] for h in s["criteria_hits"] if h["met"])
    d1 = round(15 * num / den, 2)
    scores = {"D1": d1}
    detail = []
    for d in s["dimensions"]:
        capped = round(min(d["raw"], MAX[d["id"]] * CAP[d["level"]]), 2)
        scores[d["id"]] = capped
        detail.append({"id": d["id"], "raw": d["raw"], "level": d["level"], "capped": capped,
                       "reason": d["reason"], "evidence": d["evidence"],
                       "deductions": d["deductions"]})
    raw_total = round(sum(scores.values()), 2)
    normalized = round(raw_total / 100 * 100, 1)  # 100 分制，全部维度适用
    license_ = (facts.get("license") or {}).get("spdx_guess")
    archived = bool((facts.get("repo_meta") or {}).get("archived"))
    if d1 < 8:
        verdict, why = "D", f"D1={d1:.2f}/15 < 8，整包需求覆盖不足"
    elif archived:
        verdict, why = "D", "仓库已归档"
    elif normalized >= 75 and d1 >= 12 and scores["D7"] >= 8 and license_:
        verdict, why = "A", "达到 A 门槛"
    elif 50 <= normalized < 75:
        verdict, why = "C", "总分 50–75，需改造"
    elif normalized < 50:
        verdict, why = "D", "总分 <50"
    else:
        verdict, why = "C", "未达 A 全部门槛"
    claims = rv["claims"]
    ev = sum(1 for c in claims if c.get("evidence") and c.get("verdict") in ("Confirmed", "Partial", "Contradicted"))
    key = {os.path.normpath(k).replace("\\", "/") for k in facts.get("key_files") or []}
    read = {os.path.normpath(f["path"]).replace("\\", "/") for f in rv.get("files_read") or []}
    row = {
        "repo": s["repo"], "slug": slug, "commit": s["commit"], "license": license_,
        "criteria_hits": s["criteria_hits"],
        "d1": d1, "scores": scores, "detail": detail,
        "raw_total": raw_total, "applicable_max": 75, "normalized": normalized,
        "verdict": verdict, "verdict_reason": why,
        "claims_total": len(claims), "claims_evidenced": ev,
        "evidence_coverage": round(ev / len(claims), 3) if claims else 0,
        "key_files_read": len(key & read), "key_files_total": len(key),
        "unverified_items": len(rv.get("unverified") or []),
        "review_mode": rv.get("review_mode"),
        "notes": s.get("notes", ""),
    }
    rows.append(row)
    for c in claims:
        ledger.write(json.dumps({
            "slug": slug, "repo": s["repo"], "commit": s["commit"],
            "claim_id": c["id"], "statement": c["statement"], "verdict": c["verdict"],
            "evidence": c.get("evidence") or [], "evidence_level": "E2" if c.get("evidence") else "E0/E1",
            "limitation": "静态审查；未执行目标项目" if c["verdict"] != "Unverified" else "未验证",
        }, ensure_ascii=False) + "\n")
ledger.close()

rows.sort(key=lambda r: (-r["normalized"], -r["d1"]))
payload = {
    "generated_at": "2026-12-06",
    "rubric": "V0.1 scoring-rubric.md；D1 由 10 MUST×3 + 4 SHOULD×1 计算；CAP E0 .20/E1 .50/E2 .90/E3 1.00",
    "ranking": rows,
    "counts": {"total": len(rows), "A": sum(1 for r in rows if r["verdict"] == "A"),
               "C": sum(1 for r in rows if r["verdict"] == "C"),
               "D": sum(1 for r in rows if r["verdict"] == "D")},
    "observation": "7/7 因 D1<8 被判 D；其中 5 个项目总分落在 50–75 的 C 区间，D1 硬门槛与总分结论冲突。",
}
json.dump(payload, open(os.path.join(RUN, "统一评分.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(payload["counts"], ensure_ascii=False))
for r in rows:
    print(f"{r['repo']:38} D1={r['d1']:5.2f} raw={r['raw_total']:5.1f} norm={r['normalized']:5.1f} {r['verdict']} cov={r['evidence_coverage']:.0%}")
