import json
import os
import subprocess
import sys
from datetime import datetime, timezone, timedelta

sys.stdout.reconfigure(encoding="utf-8")
BASE = r"D:\Temp\bench01"
CLONES = os.path.join(BASE, "clones")
os.makedirs(CLONES, exist_ok=True)
TZ = timezone(timedelta(hours=8))

REPOS = [
    "github/github-mcp-server",
    "assafelovic/gpt-researcher",
    "stanford-oval/storm",
    "The-PR-Agent/pr-agent",
    "langchain-ai/langgraph",
    "alibaba/open-code-review",
    "yusufkaraaslan/Skill_Seekers",
]
out = []
for repo in REPOS:
    d = os.path.join(CLONES, repo.replace("/", "__"))
    if not os.path.isdir(os.path.join(d, ".git")):
        r = subprocess.run(["git", "clone", "--depth", "1", "-q", f"https://github.com/{repo}.git", d],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("CLONE FAIL", repo, r.stderr[:200])
            out.append({"repo": repo, "error": r.stderr[:300]})
            continue
    sha = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    date = subprocess.run(["git", "-C", d, "log", "-1", "--format=%cI"], capture_output=True, text=True).stdout.strip()
    size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(d) for f in fs)
    out.append({"repo": repo, "dir": d, "commit": sha, "commit_date": date, "size_mb": round(size / 1048576, 1),
                "cloned_at": datetime.now(TZ).isoformat(timespec="seconds")})
    print(repo, sha[:10], date, f"{size/1048576:.1f}MB")
json.dump(out, open(os.path.join(BASE, "run", "clones.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
