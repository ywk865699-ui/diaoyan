import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
BASE = r"D:\Temp\bench01"
RUN = os.path.join(BASE, "run")
AUDIT = os.path.join(RUN, "audit")
os.makedirs(AUDIT, exist_ok=True)
SCRIPT = r"D:\Temp\sr_publish\diaoyan\skill-researcher-v0.1\skill-researcher\scripts\audit_repo.py"

clones = json.load(open(os.path.join(RUN, "clones.json"), encoding="utf-8"))
for c in clones:
    repo = c["repo"]
    slug = repo.replace("/", "__")
    cmd = [sys.executable, SCRIPT, "--local", c["dir"], "--repo", repo, "--out-dir", AUDIT]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(repo, "exit", r.returncode, (r.stdout or "").strip().splitlines()[-2:] if r.stdout else r.stderr[:200])
