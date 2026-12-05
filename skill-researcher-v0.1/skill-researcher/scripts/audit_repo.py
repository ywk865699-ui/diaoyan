#!/usr/bin/env python3
"""Collect verifiable facts about a GitHub repository by shallow-cloning it.

Writes <slug>.facts.json next to the audit output. Facts only:
no judgement, no scoring. Judgement goes into <slug>.review.json.

Example:
    python audit_repo.py --repo py-sit/github-search-skill \
        --workdir "%TEMP%\\sr" --out-dir 02_audit --candidates 01_candidates.jsonl
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist",
             "build", ".mypy_cache", ".pytest_cache", ".ruff_cache", "site-packages",
             ".next", ".nuxt", "target", "coverage", ".idea", ".vscode"}
TEXT_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".mjs", ".cjs", ".md", ".json", ".toml",
            ".yaml", ".yml", ".sh", ".ps1", ".go", ".rs", ".java", ".kt", ".c", ".h",
            ".cpp", ".hpp", ".cs", ".rb", ".php", ".sql", ".html", ".css", ".vue",
            ".svelte", ".txt", ".cfg", ".ini"}
CODE_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".c", ".cpp", ".rb", ".php", ".cs", ".kt", ".sh", ".ps1"}
MAX_SCAN_BYTES = 1_000_000
MAX_FILES = 20000

RISK_PATTERNS = [
    ("eval_exec", r"\b(eval|exec)\s*\(", "high", "动态执行字符串"),
    ("os_system", r"os\.system\s*\(", "high", "shell 命令执行"),
    ("shell_true", r"shell\s*=\s*True", "high", "subprocess 未转义"),
    ("node_exec", r"(child_process[^\n]{0,20}exec\(|execSync\s*\()", "high", "Node 命令执行"),
    ("curl_pipe", r"curl[^\n]{0,120}\|\s*(ba)?sh", "high", "远程脚本直接执行"),
    ("pickle", r"pickle\.loads?\s*\(", "high", "反序列化执行面"),
    ("hardcoded_secret", r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]", "high", "疑似硬编码凭据"),
    ("net_post", r"requests\.(post|put)\s*\(|fetch\s*\([^)]*method\s*:\s*['\"]POST", "medium", "数据外发"),
    ("b64", r"base64\.b64decode\s*\(", "medium", "base64 解码（可能混淆）"),
    ("torch_load", r"torch\.load\s*\(", "medium", "模型反序列化"),
    ("chmod777", r"chmod\s+0?777", "medium", "宽松权限"),
    ("ssh_access", r"\.ssh|id_rsa", "medium", "触碰用户密钥目录"),
    ("bypass_flag", r"dangerously-skip-permissions|--yolo\b", "medium", "绕过安全确认"),
    ("sudo", r"\bsudo\s+", "low", "提权命令"),
]

ENTRY_NAMES = ["SKILL.md", "README.md", "pyproject.toml", "setup.py", "setup.cfg",
               "package.json", "Makefile", "Dockerfile", "Cargo.toml", "go.mod"]
CLI_NAMES = ["main.py", "cli.py", "__main__.py", "app.py", "run.py", "index.js",
             "cli.js", "index.ts", "main.go", "src/main.py", "src/cli.py", "src/__main__.py"]

LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.txt", "LICENCE")
DEPS_NAMES = ("requirements.txt", "requirements-dev.txt", "pyproject.toml", "setup.py",
              "setup.cfg", "package.json", "environment.yml", "environment.yaml",
              "Pipfile", "Gemfile", "go.mod", "Cargo.toml", "composer.json")


def run(cmd: list[str], cwd: str | None = None, timeout: int = 300) -> tuple[int, str, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except subprocess.TimeoutExpired:
        return -9, "", "timeout"
    except FileNotFoundError as e:
        return -1, "", str(e)
    except Exception as e:  # noqa: BLE001
        return -2, "", str(e)


def is_binary(path: str) -> bool:
    try:
        with open(path, "rb") as f:
            return b"\x00" in f.read(2048)
    except OSError:
        return True


def read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def clone(repo: str, workdir: str, fresh: bool) -> tuple[str, str, str]:
    slug = repo.replace("/", "__")
    dest = os.path.join(workdir, slug)
    os.makedirs(workdir, exist_ok=True)
    if os.path.isdir(os.path.join(dest, ".git")):
        if fresh:
            import shutil
            shutil.rmtree(dest, ignore_errors=True)
        else:
            run(["git", "-C", dest, "fetch", "--depth", "1", "origin"])
            run(["git", "-C", dest, "reset", "--hard", "FETCH_HEAD"])
            return dest, "Reused local clone (fetch + reset)", ""
    rc, out, err = run(["git", "clone", "--depth", "1", "--quiet",
                        f"https://github.com/{repo}.git", dest])
    if rc != 0:
        rc2, out2, err2 = run(["git", "clone", "--depth", "1", "--filter=blob:none",
                               "--quiet", f"https://github.com/{repo}.git", dest])
        if rc2 != 0:
            return "", "failed", (err or err2)[:500]
        return dest, "git clone --depth 1 --filter=blob:none", ""
    return dest, "git clone --depth 1", ""


def walk(root: str) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace("\\", "/")
            try:
                out.append((rel, os.path.getsize(full)))
            except OSError:
                continue
            if len(out) >= MAX_FILES:
                return out
    return out


def detect_license(root: str, files: list[tuple[str, int]]) -> dict:
    for rel, _ in files:
        base = os.path.basename(rel).upper()
        if base in LICENSE_NAMES or base.startswith(("LICENSE.", "LICENCE.")):
            head = "\n".join(read_text(os.path.join(root, rel)).splitlines()[:40])
            low = head.lower()
            guess = "unknown"
            if "mit license" in low or "permission is hereby granted, free of charge" in low:
                guess = "MIT"
            elif "apache license" in low:
                guess = "Apache-2.0"
            elif "gnu affero" in low:
                guess = "AGPL"
            elif "gnu general public" in low:
                guess = "GPL"
            elif "gnu lesser" in low:
                guess = "LGPL"
            elif "mozilla public license" in low:
                guess = "MPL-2.0"
            elif "redistribution and use in source and binary" in low:
                guess = "BSD"
            elif "unlicense" in low:
                guess = "Unlicense"
            elif "creative commons" in low:
                guess = "CC"
            else:
                guess = "custom/other"
            return {"file": rel, "spdx_guess": guess, "first_line": head.splitlines()[0][:160] if head else ""}
    return {"file": None, "spdx_guess": "none", "first_line": ""}


def detect_deps(root: str, files: list[tuple[str, int]]) -> dict:
    present = [rel for rel, _ in files if os.path.basename(rel) in DEPS_NAMES and rel.count("/") <= 1]
    py: list[str] = []
    node: list[str] = []
    other: list[str] = []
    for rel in present:
        text = read_text(os.path.join(root, rel))
        if rel.endswith("requirements.txt"):
            py += [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        elif rel == "package.json":
            try:
                pkg = json.loads(text)
                node += sorted((pkg.get("dependencies") or {}).keys())
                node += sorted((pkg.get("devDependencies") or {}).keys())
            except json.JSONDecodeError:
                pass
        elif rel == "pyproject.toml":
            m = re.search(r"dependencies\s*=\s*\[(.*?)\]", text, re.S)
            if m:
                py += re.findall(r"['\"]([^'\"]+)['\"]", m.group(1))
        elif rel == "go.mod":
            other += re.findall(r"^\s*([\w./-]+)\s+v[\d.]+", text, re.M)
        elif rel in ("Cargo.toml", "Gemfile", "composer.json"):
            other.append(rel)
    clean = lambda xs: sorted({x.split("==")[0].split(">=")[0].split("[")[0].strip() for x in xs if x.strip()})[:40]
    return {"files": present, "python": clean(py), "node": clean(node), "other": other}


def detect_entry(root: str, files: list[tuple[str, int]]) -> list[dict]:
    rels = {rel for rel, _ in files}
    entries: list[dict] = []
    for name in ENTRY_NAMES:
        if name in rels:
            entries.append({"path": name, "kind": "skill" if name == "SKILL.md" else
                            ("readme" if name == "README.md" else "manifest")})
    for name in CLI_NAMES:
        if name in rels:
            entries.append({"path": name, "kind": "cli"})
    # loose scripts: top-level or scripts/ *.py/*.sh/*.ps1 (cap 6) — most small repos put logic here
    loose = [rel for rel, _ in files
             if rel.count("/") <= 1 and os.path.splitext(rel)[1].lower() in (".py", ".sh", ".ps1")
             or (rel.startswith("scripts/") and rel.count("/") == 1
                 and os.path.splitext(rel)[1].lower() in (".py", ".sh", ".ps1"))]
    for rel in sorted(loose)[:6]:
        if not any(e["path"] == rel for e in entries):
            entries.append({"path": rel, "kind": "script"})
    if "package.json" in rels:
        try:
            pkg = json.loads(read_text(os.path.join(root, "package.json")))
            if pkg.get("bin"):
                entries.append({"path": "package.json", "kind": "package_bin",
                                "detail": list(pkg["bin"].keys()) if isinstance(pkg["bin"], dict) else pkg["bin"]})
            if pkg.get("scripts"):
                entries.append({"path": "package.json", "kind": "npm_scripts",
                                "detail": list(pkg["scripts"].keys())[:10]})
        except json.JSONDecodeError:
            pass
    if "pyproject.toml" in rels:
        text = read_text(os.path.join(root, "pyproject.toml"))
        if "[project.scripts]" in text or "[tool.poetry.scripts]" in text:
            entries.append({"path": "pyproject.toml", "kind": "console_script"})
    # de-dup by (path, kind)
    seen = set()
    uniq = []
    for e in entries:
        k = (e["path"], e["kind"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(e)
    return uniq


def detect_tests(root: str, files: list[tuple[str, int]]) -> dict:
    test_files = [rel for rel, _ in files
                  if re.search(r"(^|/)(tests?|__tests__|spec)/", rel)
                  or re.search(r"(^|/)(test_[^/]+\.py|[^/]+_test\.py|[^/]+\.(test|spec)\.[jt]sx?)$", rel)]
    ci = [rel for rel, _ in files
          if rel.startswith(".github/workflows/") or rel in (".gitlab-ci.yml", "azure-pipelines.yml")]
    return {"present": bool(test_files), "files": test_files[:25], "count": len(test_files), "ci": ci[:10]}


def risk_scan(root: str, files: list[tuple[str, int]]) -> dict:
    compiled = [(label, re.compile(pat), sev, why) for label, pat, sev, why in RISK_PATTERNS]
    hits: list[dict] = []
    per_label: dict[str, int] = {}
    scanned = 0
    skipped = 0
    for rel, size in files:
        ext = os.path.splitext(rel)[1].lower()
        if ext not in TEXT_EXT and not os.path.basename(rel).startswith(("Dockerfile", "Makefile")):
            continue
        if size > MAX_SCAN_BYTES:
            skipped += 1
            continue
        full = os.path.join(root, rel)
        if is_binary(full):
            skipped += 1
            continue
        scanned += 1
        text = read_text(full)
        if not text:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if len(line) > 400:
                line = line[:400]
            for label, rx, sev, why in compiled:
                if per_label.get(label, 0) >= 4:
                    continue
                if rx.search(line):
                    hits.append({"pattern": label, "severity": sev, "why": why,
                                 "file": rel, "line": i, "snippet": line.strip()[:160]})
                    per_label[label] = per_label.get(label, 0) + 1
    order = {"high": 0, "medium": 1, "low": 2}
    hits.sort(key=lambda h: (order.get(h["severity"], 3), h["file"], h["line"]))
    return {"hits": hits, "scanned_files": scanned, "skipped_binary_or_large": skipped}


def main() -> int:
    ap = argparse.ArgumentParser(description="Shallow-clone a repo and collect audit facts")
    ap.add_argument("--repo", action="append", required=True, help="owner/name; repeatable")
    ap.add_argument("--workdir", default="", help="clone destination root (default: <temp>/skill-researcher)")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--candidates", default="", help="candidates.jsonl to merge stars/license/desc")
    ap.add_argument("--fresh", action="store_true", help="delete existing clone first")
    ap.add_argument("--local", default="", help="audit an existing local path instead of cloning (single repo)")
    args = ap.parse_args()

    workdir = args.workdir or os.path.join(os.environ.get("TEMP", "/tmp"), "skill-researcher")
    os.makedirs(args.out_dir, exist_ok=True)

    meta_map: dict[str, dict] = {}
    if args.candidates and os.path.exists(args.candidates):
        with open(args.candidates, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if obj.get("repo"):
                    meta_map[obj["repo"].lower()] = obj

    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    failures = 0

    for repo in args.repo:
        slug = repo.replace("/", "__")
        print(f"=== {repo} ===")
        if args.local:
            root, method, err = args.local, "local path", ""
        else:
            root, method, err = clone(repo, workdir, args.fresh)
        if not root:
            print(f"[fail] clone failed: {err}")
            failures += 1
            continue

        rc, commit, _ = run(["git", "-C", root, "rev-parse", "HEAD"])
        _, commit_date, _ = run(["git", "-C", root, "log", "-1", "--format=%cI"])
        _, branch, _ = run(["git", "-C", root, "rev-parse", "--abbrev-ref", "HEAD"])
        _, recent, _ = run(["git", "-C", root, "log", "-15", "--format=%ad|%s", "--date=short"])

        files = walk(root)
        dirs = set()
        for rel, _ in files:
            parts = rel.split("/")
            for i in range(1, len(parts)):
                dirs.add("/".join(parts[:i]))

        loc_by_ext: dict[str, int] = {}
        total_loc = 0
        for rel, size in files:
            ext = os.path.splitext(rel)[1].lower()
            if ext not in TEXT_EXT or size > MAX_SCAN_BYTES:
                continue
            n = len(read_text(os.path.join(root, rel)).splitlines())
            loc_by_ext[ext] = loc_by_ext.get(ext, 0) + n
            total_loc += n

        entries = detect_entry(root, files)
        deps = detect_deps(root, files)
        tests = detect_tests(root, files)
        lic = detect_license(root, files)
        risk = risk_scan(root, files)

        code_files = sorted([(rel, sz) for rel, sz in files
                             if os.path.splitext(rel)[1].lower() in CODE_EXT],
                            key=lambda x: -x[1])
        key_files: list[str] = []
        for e in entries:
            if e["kind"] in ("skill", "readme", "cli", "script", "console_script", "package_bin") and e["path"] not in key_files:
                key_files.append(e["path"])
        for rel in deps["files"][:3]:
            if rel not in key_files:
                key_files.append(rel)
        if lic["file"] and lic["file"] not in key_files:
            key_files.append(lic["file"])
        for rel, _ in code_files[:5]:
            if rel not in key_files:
                key_files.append(rel)
        key_files = key_files[:12]

        priority = []
        for name in ("SKILL.md", "README.md"):
            if name in {e["path"] for e in entries}:
                priority.append({"path": name, "why": "入口与触发条件"})
        for e in entries:
            if e["kind"] in ("cli", "script", "console_script", "package_bin") and \
                    not any(p["path"] == e["path"] for p in priority):
                priority.append({"path": e["path"], "why": "可执行入口/核心脚本"})
        for rel, _ in code_files[:3]:
            priority.append({"path": rel, "why": "核心实现候选（按体积排序，需人工确认）"})
        for rel in deps["files"][:2]:
            priority.append({"path": rel, "why": "依赖与运行环境"})
        if lic["file"]:
            priority.append({"path": lic["file"], "why": "许可证原文"})
        if tests["present"]:
            priority.append({"path": tests["files"][0], "why": "测试样例"})

        meta = meta_map.get(repo.lower(), {})
        facts = {
            "repo": repo,
            "url": f"https://github.com/{repo}",
            "slug": slug,
            "acquired_at": now,
            "method": method,
            "local_path": root,
            "commit": commit,
            "commit_date": commit_date,
            "branch": branch,
            "repo_meta": {k: meta.get(k) for k in ("stars", "forks", "license", "pushed_at",
                                                    "archived", "desc", "type_guess")},
            "tree": {
                "file_count": len(files),
                "dir_count": len(dirs),
                "total_kb": round(sum(s for _, s in files) / 1024, 1),
                "top_level": sorted({rel.split("/")[0] for rel, _ in files})[:40],
                "loc_total": total_loc,
                "loc_by_ext": dict(sorted(loc_by_ext.items(), key=lambda x: -x[1])[:10]),
            },
            "entry_points": entries,
            "deps": deps,
            "tests": tests,
            "license": lic,
            "risk": risk,
            "recent_commits": [ln for ln in recent.splitlines() if ln][:15],
            "key_files": key_files,
            "read_priority": priority,
        }
        out = os.path.join(args.out_dir, f"{slug}.facts.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(facts, f, ensure_ascii=False, indent=2)

        print(f"  commit={commit[:10]} date={commit_date[:10]} files={len(files)} loc={total_loc}")
        print(f"  license={lic['spdx_guess']} tests={'yes' if tests['present'] else 'no'} "
              f"risk_hits={len(risk['hits'])} entries={len(entries)}")
        print(f"  -> {out}")

    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
