# -*- coding: utf-8 -*-
"""Metadata triage for 398 candidates. S is reserved for source-verified deep reviews."""
import json, re, os
from datetime import datetime

RAW = r"D:\Temp\bench01\run\candidate_raw.json"
OUT = r"D:\Temp\bench01\run\benchmark-01\tiers.json"

DEEP = {
    "github/github-mcp-server", "assafelovic/gpt-researcher", "stanford-oval/storm",
    "The-PR-Agent/pr-agent", "langchain-ai/langgraph", "alibaba/open-code-review",
    "yusufkaraaslan/Skill_Seekers",
}

A_MANUAL = {
    "sourcebot-dev/sourcebot": "自托管代码搜索，覆盖多仓库索引与 agent 查询",
    "zilliztech/claude-context": "代码库语义检索 MCP，可直接作为检索层",
    "DeusData/codebase-memory-mcp": "本地代码图谱 + MCP 工具，偏上下文压缩",
    "langchain-ai/openwiki": "仓库→agent 文档，接近 README/结构综合产物",
    "tirth8205/code-review-graph": "代码智能图 + 评审上下文裁剪",
    "Alibaba-NLP/DeepResearch": "端到端 deep research agent，规划/检索/写作齐全",
    "dzhng/deep-research": "最小可读的迭代研究循环实现",
    "jina-ai/node-DeepResearch": "搜索-阅读-推理循环 + token 预算",
    "LearningCircuit/local-deep-research": "多搜索引擎 + 本地 LLM 的研究系统",
    "idosal/git-mcp": "任意 GitHub 仓库的远程 MCP 入口",
    "exa-labs/exa-mcp-server": "搜索/抓取 MCP，可作发现层",
    "reviewdog/reviewdog": "diff 级静态检查聚合，可借鉴评论定位",
    "humanlayer/humanlayer": "人工审批/中断恢复的 agent 基础设施",
    "buildermethods/agent-os": "规范驱动开发，含代码库标准注入",
    "iflytek/skillhub": "Skill 注册/版本/权限治理，接近 Skill 组合层",
    "anysearch-ai/anysearch-skill": "统一搜索 Skill，多垂直源与批量检索",
    "jordan-gibbs/hyperresearch": "持久化 wiki 式研究，强调可累积证据",
    "SkyworkAI/DeepResearchAgent": "分层规划 agent，任务分解/多子 agent",
    "vercel-labs/deepsec": "coding agent 驱动的代码安全审查",
}

GROUPS = {
    "G1_discovery": r"(github search|code search|repository search|multi[- ]source|search engine|web search|search api)",
    "G2_planning": r"(planning|planner|sub[- ]quer|query expansion|iterative|deep research|multi[- ]step|decompos)",
    "G3_filter": r"(rank|filter|dedup|candidate|screening|triage|prioriti)",
    "G4_repo_review": r"(codebase|code graph|code intelligence|\bast\b|tree-sitter|static analysis|repository analysis|repo context|code context)",
    "G5_synthesis": r"(readme|documentation|dependency|commit|issue|pull request|\bpr\b)",
    "G6_mechanism": r"(skill|workflow|pattern|template|extract)",
    "G7_scoring": r"(benchmark|evaluat|scor|rubric|judge)",
    "G8_evidence": r"(citation|provenance|trace|evidence|audit|manifest)",
    "G9_resume": r"(checkpoint|resume|interrupt|durable|session|state)",
    "G10_entry": r"(\bmcp\b|\bcli\b|agent|api)",
}

BAD_LICENSE = {"", None, "unknown", "NOASSERTION", "AGPL-3.0", "GPL-3.0", "GPL-2.0"}

OFF_DOMAIN = {
    "apache/airflow", "streamlit/streamlit", "medusajs/medusa",
    "datawhalechina/hello-agents",  # 教程仓库，不是可复用系统
}


def hits(item):
    text = " ".join([item.get("repo", ""), item.get("desc") or "", " ".join(item.get("topics") or [])]).lower()
    return [k for k, rx in GROUPS.items() if re.search(rx, text)]


def main():
    data = json.load(open(RAW, encoding="utf-8"))
    items = data["items"]
    out = []
    counts = {"S": 0, "A": 0, "B": 0, "C": 0, "D": 0}
    for it in items:
        repo = it["repo"]
        if it["status"] != "candidate":
            tier = "D"
            basis = f"预筛排除：{it['status']} / {it.get('reason','')}"
            hs = []
        elif repo in DEEP:
            tier, basis, hs = "S", "已 clone 到固定 commit 并完成源码级审查", hits(it)
        elif repo in A_MANUAL:
            tier, basis, hs = "A", "元数据命中明确能力面，待源码核验：" + A_MANUAL[repo], hits(it)
        elif repo in OFF_DOMAIN:
            tier, basis, hs = "D", "领域不符：教程/通用编排/建站，非调研系统组件", hits(it)
        else:
            hs = hits(it)
            m = it.get("months_since_push")
            stale = (999 if m is None else m) > 6
            badlic = (it.get("license") in BAD_LICENSE)
            core = [h for h in hs if h.split("_")[0] in ("G1", "G2", "G3", "G4", "G5", "G7", "G8", "G9")]
            if len(hs) >= 3 and len(core) >= 2 and not stale and not badlic:
                tier = "B"
                basis = f"元数据命中 {len(hs)} 个能力面，维护与许可尚可；未读源码"
            elif len(hs) >= 2:
                tier = "C"
                basis = f"元数据命中 {len(hs)} 个能力面" + ("；已停更>6月" if stale else "") + ("；License 风险" if badlic else "")
            else:
                tier = "D"
                basis = "元数据仅命中 0–1 个能力面，关联度不足"
        counts[tier] += 1
        out.append({
            "repo": repo, "url": it["url"], "type": it.get("type_guess"),
            "stars": it.get("stars"), "months_since_push": it.get("months_since_push"),
            "license": it.get("license"), "status": it["status"],
            "fork": it.get("fork"), "archived": it.get("archived"),
            "aliases": it.get("aliases") or [],
            "capability_hits": hs, "tier": tier, "tier_basis": basis,
            "deep_reviewed": repo in DEEP,
        })
    payload = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "total_unique": len(items), "candidate": sum(1 for x in items if x["status"] == "candidate"),
        "counts": counts,
        "method": "S=源码验证；A=人工指定的高相关待核验；B/C/D=desc+topics 关键词命中数 + 维护/License 门槛。星数不参与定级。",
        "renamed_detected": [x for x in out if x["aliases"]],
        "items": out,
    }
    json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(counts, ensure_ascii=False))
    print("renamed:", len(payload["renamed_detected"]))
    for t in ("A", "B", "C"):
        print("\n==", t)
        for x in out:
            if x["tier"] == t:
                print(f"  {x['repo']} | {x['stars']} | {x['months_since_push']}m | {x['license']} | {','.join(x['capability_hits'])}")

if __name__ == "__main__":
    main()
