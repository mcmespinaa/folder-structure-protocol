#!/usr/bin/env python3
"""Deterministic ICM / Folder Structure Protocol (FSP v2) auditor.

Usage:
    python3 scripts/fsp_audit.py [TARGET_DIR] [--json] [--strict] [--max-lines 60] [--stale-days 42]

Zero third-party dependencies (Python 3 standard library only).
Computes objective Layer 0/1 checks, broken local markdown links, case-folding
collisions, hardcoded inventory counts, and structural metrics (M1, M2, M5).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SKIP_DIRS = {
    ".git",
    ".obsidian",
    ".claude",
    ".github",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".open-next",
    "__pycache__",
    ".pytest_cache",
    "_scratch",
    ".trash",
}

ENTRY_NAMES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")
STAGE_RE = re.compile(r"^\d{2}_[a-z0-9][a-z0-9_-]*$")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
INVENTORY_RE = re.compile(r"\b\d{1,3}\s+(skills|servers|commands|projects|agents)\b", re.I)
FENCE_RE = re.compile(r"^(`{3,}|~{3,})")


def non_blank_lines(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.strip())


def parse_updated(text: str) -> str | None:
    m = re.search(r"^updated:\s*(\d{4}-\d{2}-\d{2})\s*$", text, re.M)
    return m.group(1) if m else None


def strip_code_fences(text: str) -> str:
    out = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def find_entry_file(root: Path) -> Path | None:
    for name in ENTRY_NAMES:
        p = root / name
        if p.is_file():
            return p
    return None


def walk_files(root: Path) -> tuple[list[Path], list[Path]]:
    dirs: list[Path] = []
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        cur = Path(dirpath)
        if cur != root:
            dirs.append(cur)
        for fn in sorted(filenames):
            if fn == ".DS_Store" or fn.startswith("."):
                continue
            files.append(cur / fn)
    return dirs, files


def detect_case_collisions(root: Path) -> list[dict[str, object]]:
    collisions = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        entries = list(dirnames) + list(filenames)
        seen: dict[str, list[str]] = {}
        for name in entries:
            seen.setdefault(name.lower(), []).append(name)
        for names in seen.values():
            if len(names) > 1:
                rel = Path(dirpath).relative_to(root)
                collisions.append({"dir": "." if str(rel) == "." else str(rel), "names": sorted(names)})
    return collisions


def check_broken_links(root: Path, md_files: list[Path]) -> list[dict[str, str]]:
    broken = []
    for md in md_files:
        try:
            text = strip_code_fences(md.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        for m in LINK_RE.finditer(text):
            target = m.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "file://")):
                continue
            if "{" in target or "}" in target or "<" in target or ">" in target:
                continue
            path_part = target.split("#", 1)[0].split("?", 1)[0]
            if not path_part:
                continue
            resolved = (md.parent / path_part).resolve()
            if not resolved.exists():
                broken.append({
                    "file": str(md.relative_to(root)),
                    "target": target,
                })
    return broken


def detect_form(root: Path, top_dirs: list[Path], all_files: list[Path]) -> str:
    stage_dirs = [d for d in top_dirs if STAGE_RE.match(d.name)]
    stages_sub = root / "stages"
    if not stage_dirs and stages_sub.is_dir():
        stage_dirs = [d for d in stages_sub.iterdir() if d.is_dir() and STAGE_RE.match(d.name)]
    if stage_dirs:
        return "pipeline"
    if any(f.name == "_index.md" for f in all_files):
        return "record-library"
    if len(top_dirs) >= 2:
        return "room-hub"
    return "flat"


def audit(root: Path, max_lines: int = 60, stale_days: int = 42) -> dict[str, object]:
    root = root.resolve()
    dirs, files = walk_files(root)
    top_dirs = [d for d in dirs if d.parent == root]
    md_files = [f for f in files if f.suffix.lower() == ".md"]

    entry = find_entry_file(root)
    entry_info: dict[str, object] = {"exists": False}
    warnings: list[str] = []
    errors: list[str] = []

    if entry is None:
        errors.append("Missing root entry file (AGENTS.md or CLAUDE.md)")
    else:
        text = entry.read_text(encoding="utf-8", errors="replace")
        nlines = non_blank_lines(text)
        updated = parse_updated(text)
        has_routing = bool(re.search(r"^##\s+.*routing", text, re.I | re.M))
        has_naming = bool(re.search(r"^##\s+.*naming", text, re.I | re.M))
        has_readonly = bool(re.search(r"read-only", text, re.I))
        inv_hits = [m.group(0) for m in INVENTORY_RE.finditer(strip_code_fences(text))]

        stale = False
        age_days = None
        if updated:
            try:
                age_days = (dt.date.today() - dt.date.fromisoformat(updated)).days
                stale = age_days > stale_days
            except ValueError:
                warnings.append(f"{entry.name}: invalid updated date '{updated}'")
        else:
            warnings.append(f"{entry.name}: missing 'updated: YYYY-MM-DD' frontmatter")

        if nlines > max_lines:
            errors.append(f"{entry.name}: {nlines} non-blank lines (cap is {max_lines})")
        elif nlines > 50:
            warnings.append(f"{entry.name}: {nlines} non-blank lines (ideal <= 50, cap {max_lines})")
        if not has_routing:
            warnings.append(f"{entry.name}: no Routing Table section detected")
        if not has_naming:
            warnings.append(f"{entry.name}: no Naming Conventions section detected")
        if stale and age_days is not None:
            warnings.append(f"{entry.name}: updated {updated} ({age_days}d old, threshold {stale_days}d)")
        if inv_hits:
            warnings.append(f"{entry.name}: hardcoded inventory counts ({', '.join(inv_hits[:4])})")

        # Check whether each top-level dir is mentioned in entry file
        unrouted = [d.name for d in top_dirs if d.name not in text]
        if unrouted:
            warnings.append(f"Unrouted top-level folders in {entry.name}: {', '.join(unrouted)}")

        entry_info = {
            "exists": True,
            "file": entry.name,
            "non_blank_lines": nlines,
            "updated": updated,
            "age_days": age_days,
            "has_routing": has_routing,
            "has_naming": has_naming,
            "has_readonly_markers": has_readonly,
            "unrouted_top_dirs": unrouted,
        }

    # Layer 1 CONTEXT.md check
    context_files = [f for f in md_files if f.name == "CONTEXT.md"]
    oversized_contexts = []
    for cf in context_files:
        clines = non_blank_lines(cf.read_text(encoding="utf-8", errors="replace"))
        if clines > 80:
            oversized_contexts.append({"file": str(cf.relative_to(root)), "lines": clines})
            warnings.append(f"{cf.relative_to(root)}: {clines} non-blank lines (ideal <= 80)")

    # Broken links (check entry + CONTEXT.md + README.md + skills/*/SKILL.md)
    link_scope = [
        f for f in md_files
        if f.name in {"AGENTS.md", "CLAUDE.md", "CONTEXT.md", "README.md", "SKILL.md"}
    ]
    broken_links = check_broken_links(root, link_scope)
    for b in broken_links:
        errors.append(f"Broken link in {b['file']} -> {b['target']}")

    collisions = detect_case_collisions(root)
    for c in collisions:
        errors.append(f"Case-folding collision in {c['dir']}: {', '.join(c['names'])}")

    # Structural metrics
    max_depth = max((len(f.relative_to(root).parts) - 1 for f in files), default=0)
    folder_count = len(dirs) + 1
    m1_depth_ratio = round(max_depth / max(len(top_dirs), 1), 2)
    m2_file_density = round(len(files) / max(folder_count, 1), 2)
    ctx_count = len(context_files) + (1 if entry else 0)
    content_count = max(len(files) - ctx_count, 1)
    m5_context_pct = round((ctx_count / content_count) * 100, 1)

    form = detect_form(root, top_dirs, files)

    return {
        "target": str(root),
        "date": dt.date.today().isoformat(),
        "form": form,
        "entry": entry_info,
        "context_files": [str(f.relative_to(root)) for f in context_files],
        "oversized_contexts": oversized_contexts,
        "broken_links": broken_links,
        "case_collisions": collisions,
        "metrics": {
            "total_files": len(files),
            "total_folders": folder_count,
            "top_level_folders": len(top_dirs),
            "max_depth": max_depth,
            "m1_depth_ratio": m1_depth_ratio,
            "m2_file_density": m2_file_density,
            "m5_context_to_content_pct": m5_context_pct,
        },
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def render_markdown(res: dict[str, object]) -> str:
    e = res["entry"]
    m = res["metrics"]
    lines = [
        f"# FSP Deterministic Audit -- {Path(res['target']).name}",
        f"**Date:** {res['date']} | **Detected Form:** `{res['form']}` | **Status:** {'PASS' if res['passed'] else 'FAIL'}",
        "",
        "## Layer 0 Entry",
    ]
    if e["exists"]:
        lines.append(
            f"- File: `{e['file']}` ({e['non_blank_lines']} non-blank lines, updated: `{e['updated'] or 'missing'}`)"
        )
        lines.append(
            f"- Sections: routing={'yes' if e['has_routing'] else 'no'}, naming={'yes' if e['has_naming'] else 'no'}, read-only={'yes' if e['has_readonly_markers'] else 'no'}"
        )
    else:
        lines.append("- **Missing** (`AGENTS.md` or `CLAUDE.md`)")

    lines += [
        "",
        "## Structural Metrics",
        "| Metric | Value | Ideal |",
        "|--------|-------|-------|",
        f"| M1 Depth Ratio | {m['m1_depth_ratio']} | 2--4 |",
        f"| M2 File Density | {m['m2_file_density']} | 3--10 |",
        f"| M5 Context-to-Content | {m['m5_context_to_content_pct']}% | 5--15% |",
        f"| Files / Folders | {m['total_files']} / {m['total_folders']} | -- |",
    ]
    if res["errors"]:
        lines += ["", "## Errors (Strict Gate)"] + [f"- [FAIL] {err}" for err in res["errors"]]
    if res["warnings"]:
        lines += ["", "## Warnings"] + [f"- [WARN] {w}" for w in res["warnings"]]
    if not res["errors"] and not res["warnings"]:
        lines += ["", "All mechanical checks passed with zero warnings."]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Deterministic FSP v2 folder architecture auditor.")
    ap.add_argument("target", nargs="?", default=".", help="Directory to audit (default: .)")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if any errors are found")
    ap.add_argument("--max-lines", type=int, default=60, help="Hard cap for entry non-blank lines")
    ap.add_argument("--stale-days", type=int, default=42, help="Staleness threshold in days")
    args = ap.parse_args(argv)

    target = Path(args.target)
    if not target.is_dir():
        print(f"error: not a directory: {target}", file=sys.stderr)
        return 2

    res = audit(target, max_lines=args.max_lines, stale_days=args.stale_days)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(render_markdown(res))

    if args.strict and not res["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
