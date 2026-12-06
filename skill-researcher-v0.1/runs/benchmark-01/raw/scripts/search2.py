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
    ("S1-Q3", "S1", "研究编排与多智能体调研", "topic:deep-research"),
    ("S1-Q4", "S1", "研究编排与多智能体调研", "deep-research in:name stars:>200"),
    ("S2-Q3", "S2", "代码库理解与仓库分析", "codebase agent in:description stars:>200"),
    ("S2-Q4", "S2", "代码库理解与仓库分析", "repo context in:description stars:>300"),
    ("S3-Q3", "S3", "代码审查与 PR 自动化", "topic:code-review"),
    ("S3-Q4", "S3", "代码审查与 PR 自动化", "review agent in:name stars:>300"),
    ("S4-Q3", "S4", "搜索策略规划与查询扩展", '"search agent" stars:>500'),
    ("S4-Q4", "S4", "搜索策略规划与查询扩展", '"web search" agent in:description stars:>300'),
    ("S5-Q3", "S5", "证据核验与可追溯", "topic:fact-checking"),
    ("S5-Q4", "S5", "证据核验与可追溯", "verification agent in:name stars:>200"),
    ("S6-Q3", "S6", "GitHub MCP 与代码搜索基础设施", "topic:mcp-server github"),
    ("S6-Q4", "S6", "GitHub MCP 与代码搜索基础设施", "mcp github in:name stars:>100"),
    ("S7-Q3", "S7", "Agent 编排、状态与断点续跑", "topic:agent-framework stars:>1000"),
    ("S7-Q4", "S7", "Agent 编排、状态与断点续跑", "workflow agent in:name stars:>2000"),
    ("S8-Q3", "S8", "技术调研与竞品分析自动化", "competitive intelligence agent"),
    ("S8-Q4", "S8", "技术调研与竞品分析自动化", "topic:research-automation"),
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
                   "taken": min(len(items), 20), "status": 200, "round": 2}
            print(qid, rec["total_count"], len(items))
        except Exception as e:
            rec = {"qid": qid, "strategy": sid, "strategy_name": sname, "query": q, "time": t0,
                   "total_count": None, "returned": 0, "taken": 0, "status": "error",
                   "error": str(e), "round": 2}
            print(qid, "ERR", e)
        log.write(json.dumps(rec, ensure_ascii=False) + "\n")
        log.flush()
        time.sleep(7)
print("done")
