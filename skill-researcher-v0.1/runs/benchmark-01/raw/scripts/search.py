import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

sys.stdout.reconfigure(encoding="utf-8")
BASE = r"D:\Temp\bench01"
RUN = os.path.join(BASE, "run")
RAW = os.path.join(RUN, "search_raw")
os.makedirs(RAW, exist_ok=True)
TZ = timezone(timedelta(hours=8))
UA = {"User-Agent": "bench01-audit", "Accept": "application/vnd.github+json"}

STRATEGIES = [
    ("S1", "研究编排与多智能体调研", [
        ('S1-Q1', 'deep research agent stars:>500 archived:false'),
        ('S1-Q2', '"research agent" multi-agent stars:>500 archived:false'),
    ]),
    ("S2", "代码库理解与仓库分析", [
        ('S2-Q1', 'codebase analysis agent stars:>300 archived:false'),
        ('S2-Q2', '"repo map" OR "repository understanding" LLM stars:>200 archived:false'),
    ]),
    ("S3", "代码审查与 PR 自动化", [
        ('S3-Q1', '"code review" agent LLM stars:>500 archived:false'),
        ('S3-Q2', 'pull request review automation AI stars:>300 archived:false'),
    ]),
    ("S4", "搜索策略规划与查询扩展", [
        ('S4-Q1', '"query expansion" agent search stars:>200 archived:false'),
        ('S4-Q2', '"search planning" LLM agent stars:>150 archived:false'),
    ]),
    ("S5", "证据核验与可追溯", [
        ('S5-Q1', 'citation verification agent stars:>100 archived:false'),
        ('S5-Q2', '"claim verification" LLM evidence stars:>200 archived:false'),
    ]),
    ("S6", "GitHub MCP 与代码搜索基础设施", [
        ('S6-Q1', 'github mcp server stars:>200 archived:false'),
        ('S6-Q2', 'code search mcp server stars:>100 archived:false'),
    ]),
    ("S7", "Agent 编排、状态与断点续跑", [
        ('S7-Q1', 'agent workflow orchestration checkpoint stars:>1000 archived:false'),
        ('S7-Q2', '"durable execution" agent LLM stars:>300 archived:false'),
    ]),
    ("S8", "技术调研与竞品分析自动化", [
        ('S8-Q1', '"competitive analysis" agent automation stars:>100 archived:false'),
        ('S8-Q2', '"technology research" automation agent stars:>100 archived:false'),
    ]),
]

log_path = os.path.join(RUN, "搜索日志.jsonl")
with open(log_path, "a", encoding="utf-8", newline="\n") as log:
    for sid, sname, queries in STRATEGIES:
        for qid, q in queries:
            url = ("https://api.github.com/search/repositories?q=" + urllib.parse.quote(q)
                   + "&sort=stars&order=desc&per_page=30")
            t0 = datetime.now(TZ).isoformat(timespec="seconds")
            req = urllib.request.Request(url, headers=UA)
            try:
                with urllib.request.urlopen(req, timeout=40) as r:
                    d = json.load(r)
                items = d.get("items", [])
                with open(os.path.join(RAW, qid + ".json"), "w", encoding="utf-8") as f:
                    json.dump(d, f, ensure_ascii=False)
                rec = {"qid": qid, "strategy": sid, "strategy_name": sname, "query": q,
                       "time": t0, "total_count": d.get("total_count"), "returned": len(items),
                       "taken": min(len(items), 20), "status": 200}
                print(qid, rec["total_count"], len(items))
            except Exception as e:
                rec = {"qid": qid, "strategy": sid, "strategy_name": sname, "query": q,
                       "time": t0, "total_count": None, "returned": 0, "taken": 0,
                       "status": "error", "error": str(e)}
                print(qid, "ERR", e)
            log.write(json.dumps(rec, ensure_ascii=False) + "\n")
            log.flush()
            time.sleep(7)
print("done")
