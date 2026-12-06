import glob
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta

sys.stdout.reconfigure(encoding="utf-8")
RUN = r"D:\Temp\bench01\run"
RAW = os.path.join(RUN, "search_raw")
TZ = timezone(timedelta(hours=8))

OLD = {
    "nvidia/skillevaluator", "huggingface/upskill", "lingzhi227/agent-research-skills",
    "zjunlp/skillnet", "skillaudit/skillaudit", "py-sit/github-search-skill",
    "bytedance/deer-flow",
}
DOMAIN = re.compile(
    r"github|repository|repo\b|codebase|code base|source code|code review|pull request|"
    r"research|survey|literature|deep research|search|retriev|rag|mcp|agent|workflow|"
    r"orchestrat|evidence|citation|verif|fact|context|knowledge", re.I)
OFF = re.compile(
    r"video|trading|stock|job|resume|ocr|inference engine|llm inference|serving engine|"
    r"text-to-image|image generation|music|game|chatbot ui|ui for|desktop app|"
    r"tutorial|course|book|interview|leetcode|prompt collection|awesome", re.I)

items = {}
queries = {}
source_q = {}
for p in sorted(glob.glob(os.path.join(RAW, "*.json"))):
    qid = os.path.splitext(os.path.basename(p))[0]
    d = json.load(open(p, encoding="utf-8"))
    for it in d.get("items", []):
        rid = str(it["id"])
        if rid not in items:
            lic = (it.get("license") or {}).get("spdx_id")
            items[rid] = {
                "id": rid, "repo": it["full_name"], "url": it["html_url"],
                "desc": (it.get("description") or "").strip(),
                "stars": it.get("stargazers_count"), "forks": it.get("forks_count"),
                "pushed_at": it.get("pushed_at"), "created_at": it.get("created_at"),
                "license": lic if lic and lic != "NOASSERTION" else None,
                "archived": bool(it.get("archived")), "fork": bool(it.get("fork")),
                "language": it.get("language"), "topics": it.get("topics") or [],
                "aliases": [], "queries": [], "old_known": it["full_name"].lower() in OLD,
            }
        rec = items[rid]
        if rec["repo"] != it["full_name"] and it["full_name"] not in rec["aliases"]:
            rec["aliases"].append(it["full_name"])
        rec["queries"].append(qid)
        queries[qid] = d.get("total_count")

now = datetime.now(TZ)
def months_since(s):
    try:
        return round((now - datetime.fromisoformat(s.replace("Z", "+00:00"))).days / 30.4, 1)
    except Exception:
        return 999.0

def guess_type(r):
    t = (r["repo"] + " " + r["desc"]).lower()
    if re.search(r"awesome|curated list|list of", t):
        return "awesome-list"
    if re.search(r"mcp", t):
        return "mcp"
    if re.search(r"code review|pull request|pr review|reviewer", t):
        return "code-review"
    if re.search(r"codebase|repo map|repository|repomix|context|openwiki|graph", t):
        return "repo-context"
    if re.search(r"deep research|research agent|research automation|survey|literature review|research", t):
        return "research-agent"
    if re.search(r"framework|orchestrat|multi-agent|workflow|state machine|durable", t):
        return "agent-framework"
    if re.search(r"search|retriev|rag", t):
        return "search"
    return "tool"

pool = []
for r in items.values():
    r["type_guess"] = guess_type(r)
    r["months_since_push"] = months_since(r["pushed_at"])
    domain = bool(DOMAIN.search(r["repo"] + " " + r["desc"]))
    off = bool(OFF.search(r["repo"] + " " + r["desc"]))
    reasons, status = [], "candidate"
    if r["old_known"]:
        status = "excluded_old"; reasons.append("历史已知，主动排除以证明本轮独立召回")
    elif r["archived"]:
        status = "excluded_archived"; reasons.append("已归档")
    elif r["fork"]:
        status = "excluded_fork"; reasons.append("fork 仓库")
    elif not r["desc"]:
        status = "excluded_nodesc"; reasons.append("无描述")
    elif r["type_guess"] == "awesome-list":
        status = "excluded_list"; reasons.append("清单类仓库，非机制实现")
    elif not domain or off:
        status = "excluded_domain"; reasons.append("与调研系统领域无关")
    r["status"] = status
    r["reason"] = "；".join(reasons)
    r["low_stars"] = (r["stars"] or 0) < 300
    r["stale"] = r["months_since_push"] > 6
    pool.append(r)

pool.sort(key=lambda x: (-(x["stars"] or 0)))
json.dump({"generated_at": now.isoformat(timespec="seconds"), "unique": len(pool),
           "query_total_counts": queries, "items": pool},
          open(os.path.join(RUN, "candidate_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

from collections import Counter
print("unique:", len(pool), Counter(r["status"] for r in pool))
cand = [r for r in pool if r["status"] == "candidate"]
print("candidates:", len(cand), "stale:", sum(1 for r in cand if r["stale"]), "low_stars:", sum(1 for r in cand if r["low_stars"]))
print("renamed:", [(r["repo"], r["aliases"]) for r in pool if r["aliases"]][:10])
for w in ["langchain-ai/langgraph", "yamadashy/repomix", "stanford-oval/storm", "crewaiinc/crewai", "microsoft/autogen"]:
    x = next((r for r in pool if r["repo"].lower() == w), None)
    print("CHECK", w, "=>", (x["stars"], x["license"], x["months_since_push"], x["status"]) if x else "MISSING")
