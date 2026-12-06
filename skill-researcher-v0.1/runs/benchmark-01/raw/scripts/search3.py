import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

sys.stdout.reconfigure(encoding="utf-8")
RUN = r"D:\Temp\bench01\run"
RAW = os.path.join(RUN, "search_raw")
TZ = timezone(timedelta(hours=8))
UA = {"User-Agent": "bench01-audit", "Accept": "application/vnd.github+json"}

QS = [
    ("S7-Q5", "S7", "Agent 编排、状态与断点续跑", "topic:orchestration"),
    ("S7-Q6", "S7", "Agent 编排、状态与断点续跑", "agent framework stars:>8000"),
    ("S2-Q5", "S2", "代码库理解与仓库分析", "codebase in:name stars:>3000"),
    ("S2-Q6", "S2", "代码库理解与仓库分析", "repository context in:description stars:>1000"),
    ("S6-Q5", "S6", "GitHub MCP 与代码搜索基础设施", "topic:code-search"),
    ("S1-Q5", "S1", "研究编排与多智能体调研", "topic:research-agent"),
]

log_path = os.path.join(RUN, "搜索日志.jsonl")
with open(log_path, "a", encoding="utf-8", newline="\n") as log:
    for qid, sid, sname, q in QS:
        url = ("https://api.github.com/search/repositories?q=" + urllib.parse.quote(q)
               + "&sort=stars&order=desc&per_page=30")
        t0 = datetime.now(TZ).isoformat(timespec="seconds")
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                d = json.load(r)
            items = d.get("items", [])
            with open(os.path.join(RAW, qid + ".json"), "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
            rec = {"qid": qid, "strategy": sid, "strategy_name": sname, "query": q, "time": t0,
                   "total_count": d.get("total_count"), "returned": len(items),
                   "taken": min(len(items), 20), "status": 200, "round": 3}
            print(qid, rec["total_count"], len(items))
        except Exception as e:
            rec = {"qid": qid, "strategy": sid, "strategy_name": sname, "query": q, "time": t0,
                   "total_count": None, "returned": 0, "taken": 0, "status": "error",
                   "error": str(e), "round": 3}
            print(qid, "ERR", e)
        log.write(json.dumps(rec, ensure_ascii=False) + "\n")
        log.flush()
        time.sleep(7)
print("done")
