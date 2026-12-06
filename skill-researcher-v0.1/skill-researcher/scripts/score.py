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

# 证据角色决定“这条引用最多能证明到哪一级”。角色可以由 evidence 字符串推断，
# 也可以写成 {"ref": "src/x.py:10-20", "role": "source"} 显式标注。
EVIDENCE_ROLE_MAX = {
    "readme": "E1",
    "source": "E2",
    "config": "E2",
    "test_source": "E2",
    "run_log": "E3",
    "test_output": "E3",
    "workbuddy_output": "E3",
}
EVIDENCE_ROLE_LABEL = {
    "readme": "README/文档声明",
    "source": "源码",
    "config": "配置/依赖",
    "test_source": "测试源码",
    "run_log": "运行日志",
    "test_output": "测试输出",
    "workbuddy_output": "WorkBuddy 实测输出",
}
E3_ROLES = {"run_log", "test_output", "workbuddy_output"}
VERIFICATION_SCOPES = {"local", "workbuddy", "target"}
SOURCE_EXT = (
    "py|md|json|jsonl|toml|sh|ps1|js|mjs|cjs|ts|tsx|jsx|txt|yml|yaml|cfg|ini|"
    "go|rs|java|kt|kts|c|cc|cpp|h|hpp|cs|rb|php|vue|svelte|sql|html|htm|css|"
    "scss|sass|less|xml|ipynb|r|jl|bat|cmd|lock|gradle|proto|lua|swift|m|mm|"
    "pl|ex|exs|dart|scala|clj|cljs|fs|fsx|vb|asm|s|v|sv|vhd|vhdl|tex|bib|ris|"
    "csv|tsv|mod|sum|mk|dockerfile"
)
SPECIAL_FILES = {
    "dockerfile", "makefile", "license", "licence", "notice", "copying",
    "gemfile", "rakefile", "procfile", "vagrantfile", "jenkinsfile",
}


def load_json(path: str) -> dict | None:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return None


def norm_path(p: str) -> str:
    """Normalize a repo-relative path without destroying '..' (for traversal checks)."""
    p = p.replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return p


def strip_ref(ref: str) -> tuple[str, str] | None:
    """'path/to.py:12-34 more prose' -> ('path/to.py','12-34'); non-file refs -> None.

    Only explicit file-like references are accepted. Free prose such as
    "测试未执行" is not silently treated as a file path.
    """
    ref = str(ref or "").strip().strip("`").strip()
    if not ref:
        return None
    low = ref.lower()
    if low.startswith(("facts.", "verification", "null", "n/a", "-")) or "://" in ref:
        return None
    m = re.match(
        r"^(?P<path>.+?)[:：](?P<lines>\d+(?:-\d+)?(?:\s*,\s*\d+(?:-\d+)?)*)(?=\s|$|（|\()",
        ref,
    )
    if m:
        return norm_path(m.group("path")), m.group("lines")
    m2 = re.match(rf"^(?P<path>[^\s]+\.(?:{SOURCE_EXT}))(?=\s|$)", ref, re.IGNORECASE)
    if m2:
        return norm_path(m2.group("path")), ""
    token = ref.split()[0]
    if os.path.basename(token).lower() in SPECIAL_FILES:
        return norm_path(token), ""
    return None


def infer_evidence_role(path: str) -> str:
    """Infer a conservative role from the file path. Explicit role still wins."""
    low = path.lower().replace("\\", "/")
    base = low.split("/")[-1]
    if (
        low.startswith(("docs/", "doc/"))
        or base.startswith(("readme", "changelog", "contributing", "license",
                            "licence", "notice", "copying", "skill.md",
                            "agents.md", "claude.md"))
        or base in ("license", "licence", "notice", "copying")
    ):
        return "readme"
    if (
        low.startswith(("tests/", "test/", "spec/", "__tests__/"))
        or "/tests/" in "/" + low
        or re.search(r"(^|/)(test_.*\.py|.*_test\.py|.*\.(test|spec)\.[^.]+)$", low)
    ):
        return "test_source"
    if base.endswith((".log", ".out")) or low.startswith(("logs/", "raw/")):
        return "run_log"
    return "source"


def parse_evidence(item: object) -> tuple[str, str, str] | None:
    """Return (path, lines, role) from a string or an explicit evidence object."""
    role = ""
    if isinstance(item, dict):
        role = str(item.get("role") or item.get("evidence_role") or item.get("kind") or "").strip().lower()
        if item.get("ref"):
            ref = str(item["ref"])
        elif item.get("path"):
            ref = str(item["path"])
            if item.get("lines"):
                ref += ":" + str(item["lines"])
        else:
            return None
    else:
        ref = str(item or "")
    parsed = strip_ref(ref)
    if parsed is None:
        return None
    path, lines = parsed
    if not role:
        role = infer_evidence_role(path)
    return path, lines, role


def role_ceiling(roles: list[str]) -> str:
    """Highest evidence level that a set of static evidence roles can support."""
    if not roles:
        return "E0"
    rank = max(LEVEL_ORDER.index(EVIDENCE_ROLE_MAX.get(r, "E0")) for r in roles)
    return LEVEL_ORDER[rank]


def level_min(a: str, b: str) -> str:
    return a if LEVEL_ORDER.index(a) <= LEVEL_ORDER.index(b) else b


class Checker:
    def __init__(self, root: str | None, facts: dict | None = None):
        self.root = os.path.realpath(root) if root else None
        self.facts = facts or {}
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.last_role = ""

    def _err(self, where: str, msg: str) -> None:
        self.errors.append(f"{where}: {msg}")

    def _read_head(self, full: str) -> bytes:
        with open(full, "rb") as f:
            return f.read(1)

    def _resolve(self, path: str, where: str) -> str | None:
        if not self.root:
            self._err(where, "facts.local_path 缺失或不是目录，无法校验证据路径")
            return None
        raw = path.replace("\\", "/").strip()
        if not raw:
            self._err(where, "空引用")
            return None
        if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
            self._err(where, f"证据路径必须是项目内相对路径，收到绝对路径 -> {path}")
            return None
        norm = os.path.normpath(raw)
        norm_cmp = norm.replace("\\", "/")
        if norm_cmp == ".." or norm_cmp.startswith("../"):
            self._err(where, f"路径穿越被拒绝 -> {path}")
            return None
        full = os.path.realpath(os.path.join(self.root, norm.replace("/", os.sep)))
        try:
            inside = os.path.normcase(os.path.commonpath([self.root, full])) == os.path.normcase(self.root)
        except ValueError:
            inside = False
        if not inside:
            self._err(where, f"路径解析后超出项目根目录 -> {path}")
            return None
        if not os.path.isfile(full):
            self._err(where, f"证据文件不存在或不是普通文件 -> {path}")
            return None
        try:
            self._read_head(full)
        except OSError as e:
            self._err(where, f"证据文件无法读取 -> {path}（{e}）")
            return None
        return full

    def _line_count(self, full: str, where: str) -> int | None:
        try:
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                return sum(1 for _ in f)
        except OSError as e:
            self._err(where, f"证据文件无法读取 -> {full}（{e}）")
            return None

    def file_ok(self, path: str, where: str = "files_read") -> bool:
        return self._resolve(path, where) is not None

    def _check_facts_ref(self, ref: str, where: str) -> bool:
        if not self.facts:
            self._err(where, "facts.* 引用存在，但当前没有可读取的 facts 数据")
            return False
        for token in re.split(r"\s*;\s*", ref):
            token = token.strip()
            m = re.match(r"^facts\.([A-Za-z0-9_.]+)(?:\s*=\s*(.*))?$", token)
            if not m:
                self._err(where, f"facts 引用格式非法 -> {ref!r}")
                return False
            keys = m.group(1).split(".")
            cur: object = self.facts
            for key in keys:
                if not isinstance(cur, dict) or key not in cur:
                    # 兼容早期记录的简写：facts.file_count == facts.tree.file_count
                    if key == "file_count" and isinstance(cur, dict):
                        cur = cur.get("tree", {})
                        if isinstance(cur, dict) and "file_count" in cur:
                            cur = cur["file_count"]
                            continue
                    self._err(where, f"facts 引用键不存在 -> {ref!r}")
                    return False
                cur = cur[key]
            expected = m.group(2)
            if expected is not None:
                actual = "" if cur is None else str(cur)
                exp = expected.strip().strip('"')
                # 日期允许只写 YYYY-MM-DD；其他值要求完整一致。
                if not (actual.lower() == exp.lower() or actual.lower().startswith(exp.lower())):
                    self._err(where, f"facts 值与引用不一致 -> {ref!r}（实际 {actual!r}）")
                    return False
        self.last_role = "config"
        self.warnings.append(f"{where}: facts.* 是机器事实引用，不是文件行号证据 -> {ref!r}")
        return True

    def check_ref(self, ref: object, where: str, require_lines: bool = True) -> bool:
        if isinstance(ref, str) and ref.strip().lower().startswith("facts."):
            return self._check_facts_ref(ref.strip(), where)
        parsed = parse_evidence(ref)
        if parsed is None:
            self._err(where, f"空引用或不是可校验的文件引用 -> {ref!r}")
            return False
        path, lines, role = parsed
        self.last_role = role
        if role not in EVIDENCE_ROLE_MAX:
            self._err(where, f"未知 evidence role -> {role!r}")
            return False
        inferred = infer_evidence_role(path)
        if role in E3_ROLES and inferred == "readme":
            self._err(where, f"README/文档不能标记为运行或测试输出证据 -> {ref!r}")
            return False
        if role == "source" and inferred == "readme":
            self._err(where, f"README/文档不能标记为源码证据 -> {ref!r}")
            return False

        full = self._resolve(path, where)
        if full is None:
            return False
        if not lines:
            # 整文件引用只允许文档/测试源码/特殊文件；源码必须给行号。
            base = os.path.basename(path).lower()
            if role in ("readme", "test_source") or base in SPECIAL_FILES:
                return True
            if require_lines:
                self._err(where, f"证据引用缺少行号（格式 path:line）-> {ref!r}")
                return False
            return True

        total = self._line_count(full, where)
        if total is None:
            return False
        for part in re.split(r"\s*,\s*", lines):
            m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
            if not m:
                self._err(where, f"行号格式非法 -> {ref!r}")
                return False
            start = int(m.group(1))
            end = int(m.group(2) or start)
            if start < 1 or end < 1:
                self._err(where, f"行号必须从 1 开始 -> {ref!r}")
                return False
            if end < start:
                self._err(where, f"起止行号反向（{start}-{end}）-> {ref!r}")
                return False
            if start > total or end > total:
                self._err(where, f"行号越界：文件共 {total} 行，引用 {start}-{end} -> {ref!r}")
                return False
        return True


def verification_records(review: dict) -> list[dict]:
    records = review.get("verification") or []
    return [v for v in records if isinstance(v, dict)]


def check_e3_support(ck: Checker, review: dict, dim: dict, where: str) -> bool:
    """E3 needs a captured run/test record and an explicit environment scope."""
    scope = str(dim.get("verification_scope") or "").strip().lower()
    if scope and scope not in VERIFICATION_SCOPES:
        ck._err(where, f"verification_scope 必须是 {sorted(VERIFICATION_SCOPES)}，收到 {scope!r}")
        return False
    wanted = [str(x) for x in (dim.get("verification_ids") or [])]
    found = []
    for v in verification_records(review):
        if wanted and str(v.get("id", "")) not in wanted:
            continue
        if v.get("exit") is None:
            continue
        vscope = str(v.get("scope") or "").strip().lower()
        if vscope not in VERIFICATION_SCOPES:
            continue
        if scope and vscope != scope:
            continue
        found.append(v)
    if not found:
        ck._err(where, "E3 缺少带 scope/exit 的实际运行或测试记录；静态审查最多 E2")
        return False
    if wanted:
        missing = set(wanted) - {str(v.get("id", "")) for v in found}
        if missing:
            ck._err(where, f"verification_ids 未找到带 scope/exit 的运行记录 -> {sorted(missing)}")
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
        if not root:
            all_errors.append(f"{slug}: facts.local_path 缺失，无法校验证据路径（不按 fail-open 放行）")
        elif not os.path.isdir(root):
            all_errors.append(f"{slug}: facts.local_path 不是目录 -> {root}")
        ck = Checker(root if root and os.path.isdir(root) else None, facts)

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
            h_ev = h.get("evidence")
            if met and not h_ev:
                all_errors.append(f"{slug}/{hid}: met=true 但没有 evidence，按未命中计")
                met = False
            if met:
                num += w
                ck.check_ref(h_ev, f"{slug}/{hid}")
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
            roles: list[str] = []
            for ref in ev:
                parsed = parse_evidence(ref)
                if parsed:
                    roles.append(parsed[2])
                ck.check_ref(ref, f"{slug}/{did}")

            static_ceiling = role_ceiling(roles)
            effective = level
            if level == "E3":
                run_ok = check_e3_support(ck, review, d, f"{slug}/{did}")
                if static_ceiling == "E1":
                    all_errors.append(
                        f"{slug}/{did}: README/文档声明只能到 E1，不能支撑 E3 运行验证")
                    effective = "E1"
                elif run_ok and static_ceiling >= "E2":
                    effective = "E3"
                else:
                    effective = level_min(level, static_ceiling)
            elif level == "E2" and static_ceiling == "E1":
                # 旧记录常见：D6 维护性用 README 说明版本节奏。保留分数，
                # 但明确标注“这是文档声明，不是源码确认”，不静默升格。
                ck.warnings.append(
                    f"{slug}/{did}: 证据只有 README/文档，严格说只到 E1；当前 E2 记录需人工复核")
            if effective != level:
                level = effective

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
                           "evidence_roles": roles,
                           "verification_scope": d.get("verification_scope", ""),
                           "deductions": ded, "confidence": CONF[level],
                           "na_reason": d.get("na_reason", "")})

        # --- claims referenced from scores must exist in review ---
        known_claims = {c.get("id") for c in (review.get("claims") or [])}
        for c in (review.get("claims") or []):
            verdict = c.get("verdict")
            evs = c.get("evidence") or []
            if verdict in ("Confirmed", "Partial", "Contradicted") and not evs:
                all_errors.append(f"{slug}/{c.get('id')}: verdict={verdict} 但无 evidence")
            for ref in evs:
                if verdict in ("Confirmed", "Partial", "Contradicted"):
                    ck.check_ref(ref, f"{slug}/{c.get('id')}")
                elif parse_evidence(ref):
                    # Unverified / Absent 允许“搜索范围说明”这类文字；
                    # 但如果写成了文件引用，仍然要能定位到真实文件。
                    ck.check_ref(ref, f"{slug}/{c.get('id')}", require_lines=False)

        for f in (review.get("files_read") or []):
            path = str(f.get("path", "") or "")
            lines = str(f.get("lines", "") or "")
            if lines:
                ck.check_ref(f"{path}:{lines}", f"{slug}/files_read")
            elif not ck.file_ok(path, f"{slug}/files_read"):
                all_errors.append(f"{slug}: files_read 中的路径不存在 -> {path}")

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
        for warning in ck.warnings:
            print(f"[warn] {warning}")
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
            roles = d.get("evidence_roles") or []
            ev = "<br>".join(
                f"`{e}` [{roles[i] if i < len(roles) else '?'}]"
                for i, e in enumerate(d["evidence"])
            ) or "—"
            if d.get("verification_scope"):
                ev += f"<br>运行环境：{d['verification_scope']}"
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
        note = f"> 共 {len(all_dims)} 个评分维度：E3（有 scope/exit 的实机验证）{len(e3)} 处"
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
