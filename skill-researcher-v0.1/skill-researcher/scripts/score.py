#!/usr/bin/env python3
"""Validate evidence, apply evidence caps, compute scores and coverage.

Inputs (inside --run-dir):
    02_audit/<slug>.facts.json    produced by audit_repo.py  (facts, not editable)
    02_audit/<slug>.review.json   written by the agent      (claims, files_read, verification)
    scores/<slug>.json            written by the agent      (per-dimension judgement)

Outputs:
    03_evaluation.md, 03_ranking.md
    <home>/db/decisions.jsonl (appended, if the db directory exists)

Exit code 1 on any validation error: fix the evidence or the score, not the script.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

DIMENSIONS = [
    {"id": "D1", "name": "需求匹配度", "max": 15, "computed": True},
    {"id": "D2", "name": "自主调研能力", "max": 15},
    {"id": "D3", "name": "源码审查能力", "max": 15},
    {"id": "D4", "name": "证据可靠性", "max": 15},
    {"id": "D5", "name": "实际执行与验证能力", "max": 15},
    {"id": "D6", "name": "持续迭代能力", "max": 10},
    {"id": "D7", "name": "WorkBuddy 适配性", "max": 10},
    {"id": "D8", "name": "安全性与维护性", "max": 5},
]
CAP = {"E0": 0.20, "E1": 0.50, "E2": 0.90, "E3": 1.00}
LEVEL_ORDER = ["E0", "E1", "E2", "E3"]
CONF = {"E0": "none", "E1": "low", "E2": "medium", "E3": "high"}


def load_json(path: str) -> dict | None:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return None


def norm_path(p: str) -> str:
    return p.replace("\\", "/").lstrip("./")


def strip_ref(ref: str) -> tuple[str, str] | None:
    """'path/to.py:12-34 more prose' -> ('path/to.py','12-34'); non-file refs -> None."""
    ref = ref.strip().strip("`")
    low = ref.lower()
    if low.startswith(("facts.", "verification", "null", "n/a", "-")) or "://" in ref:
        return None
    m = re.match(r"^([^:：\s]+)[:：](\d+(?:-\d+)?)", ref)
    if m:
        return norm_path(m.group(1)), m.group(2)
    m2 = re.match(r"^([A-Za-z0-9_./\\-]+\.(?:py|md|json|jsonl|toml|sh|ps1|js|ts|txt|yml|yaml|cfg|ini))", ref)
    if m2:
        return norm_path(m2.group(1)), ""
    if "/" in ref or "." in ref:
        return norm_path(ref.split()[0]), ""
    return None


class Checker:
    def __init__(self, root: str | None):
        self.root = root
        self.errors: list[str] = []

    def file_ok(self, path: str) -> bool:
        p = norm_path(path)
        if not p:
            return False
        if self.root:
            full = os.path.join(self.root, p.replace("/", os.sep))
            if os.path.isfile(full):
                return True
            base = p.split("/")[-1]
            for dirpath, _, filenames in os.walk(self.root):
                if base in filenames:
                    return True
            return False
        return True

    def check_ref(self, ref: str, where: str) -> bool:
        parsed = strip_ref(ref)
        if parsed is None:
            return True
        path, _lines = parsed
        if not self.file_ok(path):
            self.errors.append(f"{where}: 证据文件不存在 -> {ref}")
            return False
        return True


def compute_coverage(facts: dict, review: dict, dims: list[dict]) -> dict:
    claims = review.get("claims") or []
    total = len(claims)
    evidenced = sum(1 for c in claims
                    if c.get("evidence") and c.get("verdict") in ("Confirmed", "Partial", "Contradicted"))
    unverified = sum(1 for c in claims
                     if c.get("verdict") == "Unverified" or (not c.get("evidence") and c.get("verdict") != "Absent"))
    key = [norm_path(k) for k in (facts.get("key_files") or [])]
    read = {norm_path(f.get("path", "")) for f in (review.get("files_read") or [])}
    static = (len([k for k in key if k in read]) / len(key)) if key else 0.0

    runnable = [e for e in (facts.get("entry_points") or [])
                if e.get("kind") in ("cli", "console_script", "package_bin", "script")]
    run_names = [os.path.basename(norm_path(e.get("path", ""))) for e in runnable]
    verif = review.get("verification") or []
    ok_runs = [v for v in verif if v.get("exit") == 0]
    entries_run = 0
    if runnable:
        hit = set()
        for v in ok_runs:
            cmd = str(v.get("what", ""))
            for nm in run_names:
                if nm and nm in cmd:
                    hit.add(nm)
        entries_run = len(hit)
        runtime = min(1.0, entries_run / len(runnable))
    else:
        runtime = 1.0 if ok_runs else 0.0

    verified_dims = len([d for d in dims if d["level"] in ("E2", "E3")])
    evidence_cov = (evidenced / total) if total else 0.0
    return {
        "claims_total": total,
        "claims_evidenced": evidenced,
        "unverified_claims": unverified,
        "unverified_items": len(review.get("unverified") or []),
        "evidence_coverage": round(evidence_cov, 3),
        "static_coverage": round(static, 3),
        "key_files_read": len([k for k in key if k in read]),
        "key_files_total": len(key),
        "runtime_coverage": round(runtime, 3),
        "runnable_entries": len(runnable),
        "entries_run": entries_run,
        "successful_runs": len(ok_runs),
        "verified_dimensions": verified_dims,
    }


def suggest_verdict(r: dict) -> tuple[str, str]:
    d1, d7, total = r["d1"], r["scores"]["D7"], r["normalized"]
    lic = (r["license"] or "none").lower()
    if d1 < 8:
        return "D", f"D1={d1:.1f}/15 < 8，核心需求对不上"
    if r.get("archived"):
        return "D", "仓库已归档"
    if total >= 75 and d1 >= 12 and d7 >= 8 and lic not in ("none", "unknown", ""):
        return "A", f"总分 {total:.1f}、D1 {d1:.1f}、D7 {d7:.0f}、License {lic}"
    if lic in ("none", "") and total >= 75:
        return "C", "能力达标但无 License，只能借鉴设计/自行实现，不能复制代码"
    if 50 <= total < 75:
        return "C", f"总分 {total:.1f}（50–75），需改造"
    if total < 50:
        return "D", f"总分 {total:.1f} < 50"
    return "C", "未达 A 的全部门槛，按改造处理"


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate and score a Skill Researcher run")
    ap.add_argument("--run-dir", default=".")
    ap.add_argument("--audit-dir", default="02_audit")
    ap.add_argument("--scores-dir", default="scores")
    ap.add_argument("--db", default="", help="db dir for decisions.jsonl; default <run>/../db")
    ap.add_argument("--no-db", action="store_true")
    args = ap.parse_args()

    run = os.path.abspath(args.run_dir)
    audit_dir = os.path.join(run, args.audit_dir)
    scores_dir = os.path.join(run, args.scores_dir)

    score_files = sorted(glob.glob(os.path.join(scores_dir, "*.json")))
    if not score_files:
        print(f"[fail] no scores found in {scores_dir}")
        return 1

    all_errors: list[str] = []
    results: list[dict] = []

    for sp in score_files:
        slug = os.path.splitext(os.path.basename(sp))[0]
        s = load_json(sp)
        if not s:
            all_errors.append(f"{slug}: scores 文件不是合法 JSON")
            continue
        facts = load_json(os.path.join(audit_dir, f"{slug}.facts.json")) or {}
        review = load_json(os.path.join(audit_dir, f"{slug}.review.json")) or {}
        if not facts:
            all_errors.append(f"{slug}: 缺少 {slug}.facts.json（先跑 audit_repo.py）")
            continue
        if not review:
            all_errors.append(f"{slug}: 缺少 {slug}.review.json（claims / files_read 是评分的证据来源）")
            continue

        root = facts.get("local_path")
        if root and not os.path.isdir(root):
            root = None
        ck = Checker(root)

        # --- criteria (D1) ---
        hits = s.get("criteria_hits") or []
        if not hits:
            all_errors.append(f"{slug}: criteria_hits 为空，D1 无法计算")
        seen_ids = set()
        num = den = 0.0
        for h in hits:
            hid = h.get("id", "?")
            if hid in seen_ids:
                all_errors.append(f"{slug}: criteria_hits 中 id 重复 -> {hid}")
            seen_ids.add(hid)
            w = float(h.get("weight", 0) or 0)
            den += w
            met = bool(h.get("met"))
            if met and not (h.get("evidence") or "").strip():
                all_errors.append(f"{slug}/{hid}: met=true 但没有 evidence，按未命中计")
                met = False
            if met:
                num += w
                ck.check_ref(str(h.get("evidence")), f"{slug}/{hid}")
        d1 = round(15 * (num / den), 2) if den else 0.0

        # --- dimensions ---
        given = {d.get("id"): d for d in (s.get("dimensions") or [])}
        scores: dict[str, float] = {}
        detail: list[dict] = []
        for spec in DIMENSIONS:
            did = spec["id"]
            if spec.get("computed"):
                scores[did] = d1
                continue
            d = given.get(did)
            if not d:
                all_errors.append(f"{slug}: 缺少维度 {did} {spec['name']}")
                continue
            level = str(d.get("level", "")).upper()
            if level not in CAP:
                all_errors.append(f"{slug}/{did}: level 必须是 E0–E3，收到 {level!r}")
                level = "E0"
            raw = float(d.get("raw", 0) or 0)
            if raw < 0 or raw > spec["max"]:
                all_errors.append(f"{slug}/{did}: raw={raw} 超出 0–{spec['max']}")
                raw = max(0.0, min(raw, spec["max"]))
            na = bool(d.get("na"))
            if na and not d.get("na_reason"):
                all_errors.append(f"{slug}/{did}: na=true 必须给 na_reason")
            ev = d.get("evidence") or []
            if not ev:
                all_errors.append(f"{slug}/{did}: evidence 为空，不允许无证据打分")
            for ref in ev:
                ck.check_ref(str(ref), f"{slug}/{did}")
            ded = d.get("deductions") or []
            if not na and ded:
                ssum = sum(float(x.get("points", 0) or 0) for x in ded)
                if abs(ssum - (spec["max"] - raw)) > 0.01:
                    all_errors.append(
                        f"{slug}/{did}: 扣分合计 {ssum} != {spec['max']} - raw({raw}) = {spec['max'] - raw}")
            capped = raw if na else min(raw, spec["max"] * CAP[level])
            capped = round(capped, 2)
            scores[did] = capped
            detail.append({"id": did, "name": spec["name"], "max": spec["max"], "raw": raw,
                           "level": level, "capped": capped, "na": na,
                           "reason": d.get("reason", ""), "evidence": ev,
                           "deductions": ded, "confidence": d.get("confidence", CONF[level]),
                           "na_reason": d.get("na_reason", "")})

        # --- claims referenced from scores must exist in review ---
        known_claims = {c.get("id") for c in (review.get("claims") or [])}
        for c in (review.get("claims") or []):
            if c.get("verdict") in ("Confirmed", "Partial", "Contradicted") and not c.get("evidence"):
                all_errors.append(f"{slug}/{c.get('id')}: verdict={c.get('verdict')} 但无 evidence")
            for ref in (c.get("evidence") or []):
                ck.check_ref(str(ref), f"{slug}/{c.get('id')}")

        for f in (review.get("files_read") or []):
            if not ck.file_ok(f.get("path", "")):
                all_errors.append(f"{slug}: files_read 中的路径不存在 -> {f.get('path')}")

        # --- totals ---
        na_ids = [d["id"] for d in detail if d["na"]]
        applicable_max = sum(spec["max"] for spec in DIMENSIONS if spec["id"] not in na_ids)
        raw_total = round(sum(scores.values()), 2)
        normalized = round(raw_total / applicable_max * 100, 1) if applicable_max else 0.0
        coverage = compute_coverage(facts, review, detail)
        lowest = None
        weakest = []
        if detail:
            lvl = min(d["level"] for d in detail)
            weakest = [d["id"] for d in detail if d["level"] == lvl]
            lowest = f"{lvl}（{len(weakest)} 项：{','.join(weakest)}）"

        row = {
            "repo": s.get("repo") or facts.get("repo"),
            "slug": slug,
            "commit": s.get("commit") or facts.get("commit"),
            "d1": d1,
            "scores": scores,
            "detail": detail,
            "raw_total": raw_total,
            "applicable_max": applicable_max,
            "normalized": normalized,
            "coverage": coverage,
            "license": (facts.get("license") or {}).get("spdx_guess"),
            "archived": (facts.get("repo_meta") or {}).get("archived"),
            "stars": (facts.get("repo_meta") or {}).get("stars"),
            "pushed_at": (facts.get("repo_meta") or {}).get("pushed_at") or facts.get("commit_date"),
            "lowest_dim": lowest or "",
            "na_dims": na_ids,
            "notes": s.get("notes", ""),
        }
        row["verdict"], row["verdict_reason"] = suggest_verdict(row)
        results.append(row)

        if ck.errors:
            all_errors.extend(ck.errors)
        print(f"[ok] {row['repo']}: raw={raw_total:.1f} norm={normalized:.1f} "
              f"verdict={row['verdict']} evidence_cov={coverage['evidence_coverage']:.0%}")

    if all_errors:
        print("\n=== 校验失败，未生成报告 ===")
        for e in all_errors:
            print(" - " + e)
        print(f"\n共 {len(all_errors)} 处。请修正证据或分数后重跑；不要修改脚本迁就结论。")
        return 1

    results.sort(key=lambda r: (-r["normalized"], -r["d1"]))
    now = datetime.now(timezone.utc).astimezone()

    # ---------- 03_evaluation.md ----------
    lines = ["# 统一评分表", "",
             f"> 生成时间：{now.isoformat(timespec='seconds')}　口径：references/scoring-rubric.md v1",
             f"> 候选数：{len(results)}　排序依据：归一化总分", ""]
    lines += ["## 1. 总分", "",
              "| 排名 | 仓库 | 总分 | 归一化 | " + " | ".join(d["id"] for d in DIMENSIONS) + " | 证据覆盖率 | 最低置信维度 |",
              "|---|---|---|---|" + "---|" * len(DIMENSIONS) + "---|---|"]
    for i, r in enumerate(results, 1):
        cells = " | ".join(f"{r['scores'].get(d['id'], 0):g}" for d in DIMENSIONS)
        lines.append(f"| {i} | [{r['repo']}](https://github.com/{r['repo']}) | {r['raw_total']:g}/100 | "
                     f"{r['normalized']:g} | {cells} | {r['coverage']['evidence_coverage']:.0%} | {r['lowest_dim']} |")

    lines += ["", "## 2. 逐项依据", ""]
    for r in results:
        lines += [f"### {r['repo']} — 原始分 {r['raw_total']:g} / 归一化 {r['normalized']:g}"
                  f"（`{r['commit'][:10] if r['commit'] else 'n/a'}`）", ""]
        lines += ["| 维度 | 原始分 | 等级 | 封顶后 | 依据 | 扣分 | 置信度 |", "|---|---|---|---|---|---|---|"]
        lines.append(f"| D1 需求匹配度 | — | — | {r['d1']:g}/15 | criteria_hits 命中率 | — | — |")
        for d in r["detail"]:
            ded = "；".join(f"-{x.get('points')} {x.get('reason')}" for x in d["deductions"]) or "—"
            ev = "<br>".join(f"`{e}`" for e in d["evidence"]) or "—"
            reason = (d["reason"] or "").replace("|", "/")
            lines.append(f"| {d['id']} {d['name']} | {d['raw']:g}/{d['max']} | {d['level']} | "
                         f"{d['capped']:g}/{d['max']} | {ev}<br>{reason} | {ded} | {d['confidence']} |")
        if r["na_dims"]:
            lines.append(f"\n> N/A 维度：{', '.join(r['na_dims'])}（归一化分按适用满分 {r['applicable_max']} 计算）")
        if r["notes"]:
            lines.append(f"\n> 备注：{r['notes']}")
        lines.append("")

    lines += ["## 3. 覆盖率", "",
              "| 仓库 | 证据覆盖率 | 关键文件命中率 | 入口脚本执行率 | 未验证事项数 | 入口脚本 | 成功执行(含非入口) |",
              "|---|---|---|---|---|---|---|"]
    for r in results:
        c = r["coverage"]
        lines.append(f"| {r['repo']} | {c['evidence_coverage']:.0%} ({c['claims_evidenced']}/{c['claims_total']}) | "
                     f"{c['static_coverage']:.0%} ({c['key_files_read']}/{c['key_files_total']}) | "
                     f"{c['runtime_coverage']:.0%} ({c['entries_run']}/{c['runnable_entries']}) | {c['unverified_items']} | "
                     f"{c['runnable_entries']} | {c['successful_runs']} |")
    lines += ["", "> 覆盖率衡量“我们知道多少”，不衡量“它有多好”。覆盖率低的高分必须视为低置信结论。",
              "> 关键文件命中率 = 已读文件 ∩ facts.key_files / key_files；入口脚本执行率按命令中的脚本名与实际入口匹配，非入口脚本的成功执行只计入末列。", ""]

    with open(os.path.join(run, "03_evaluation.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # ---------- 03_ranking.md ----------
    rk = ["# 排名与分档", "",
          "> A=直接使用，B=组合使用（在报告层判定，脚本只给单仓建议），C=改造使用，D=淘汰",
          "> 门槛：A 需 D1≥12 且 D7≥8 且 归一化≥75 且 License 允许且无阻断风险；D1<8 或已归档直接 D", ""]
    rk += ["| 排名 | 仓库 | 归一化 | D1 | D7 | License | 建议 | 理由 |", "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(results, 1):
        rk.append(f"| {i} | {r['repo']} | {r['normalized']:g} | {r['d1']:g} | {r['scores'].get('D7', 0):g} | "
                  f"{r['license']} | **{r['verdict']}** | {r['verdict_reason']} |")
    rk += ["", "## 同档合并", ""]
    if len(results) >= 2:
        gaps = [results[i]["normalized"] - results[i + 1]["normalized"] for i in range(len(results) - 1)]
        tight = [(results[i]["repo"], results[i + 1]["repo"]) for i, g in enumerate(gaps) if g < 3]
        rk.append("分差 < 3 视为同档，需用定性理由决胜：" + ("；".join(f"{a} ≈ {b}" for a, b in tight) if tight else "无"))
    rk += ["", "## 最低置信维度（结论软肋）", ""]
    for r in results:
        rk.append(f"- **{r['repo']}**：{r['lowest_dim']}")
    all_dims = [(r["repo"], d) for r in results for d in r["detail"]]
    if all_dims:
        e3 = [f"{repo}/{d['id']}" for repo, d in all_dims if d["level"] == "E3"]
        e2 = sum(1 for _, d in all_dims if d["level"] == "E2")
        note = f"> 共 {len(all_dims)} 个评分维度：E3（实机验证）{len(e3)} 处"
        if e3:
            note += f"（{', '.join(e3)}），其余按 E2 封顶 90%"
        else:
            note += "，全部维度止于 E2 及以下，分数已按对应等级封顶"
        note += f"；E2 共 {e2} 个。分数高不代表「可放心使用」，只代表「证据较多」。"
        rk += ["", note]
    with open(os.path.join(run, "03_ranking.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(rk))

    # ---------- decisions.jsonl ----------
    if not args.no_db:
        db = args.db or os.path.join(os.path.dirname(os.path.dirname(run)), "db")
        if os.path.isdir(db):
            stamp = now.strftime("%Y%m%d")
            path = os.path.join(db, "decisions.jsonl")
            existing = set()
            if os.path.exists(path):
                with open(path, encoding="utf-8", errors="replace") as f:
                    for line in f:
                        try:
                            existing.add(json.loads(line).get("id"))
                        except json.JSONDecodeError:
                            continue
            added = 0
            with open(path, "a", encoding="utf-8") as f:
                for i, r in enumerate(results, 1):
                    rec = {
                        "id": f"d-{stamp}-{i:02d}-{r['slug'][:24]}",
                        "date": now.date().isoformat(),
                        "repo": r["repo"],
                        "commit": r["commit"],
                        "verdict": r["verdict"],
                        "total": r["raw_total"],
                        "normalized": r["normalized"],
                        "d1": r["d1"],
                        "license": r["license"],
                        "coverage": r["coverage"],
                        "lowest_dim": r["lowest_dim"],
                        "next_recheck": (now + timedelta(days=90)).date().isoformat(),
                    }
                    if rec["id"] in existing:
                        continue
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    added += 1
            print(f"[db] decisions -> {path} (+{added})")
        else:
            print(f"[db] skipped（{db} 不存在，先初始化调研工作区）")

    print(f"\n[done] {os.path.join(run, '03_evaluation.md')}")
    print(f"[done] {os.path.join(run, '03_ranking.md')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
