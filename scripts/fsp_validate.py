#!/usr/bin/env python3
"""Deterministic ICM Layer 2 pipeline contract validator (FSP v2).

Usage:
    python3 scripts/fsp_validate.py [PIPELINE_ROOT] [--json] [--strict]

Zero third-party dependencies (Python 3 standard library only).
Discovers numbered stages (`NN_*/` or `stages/NN_*/`), verifies required contract
sections (`Inputs`, `Process`, `Outputs`), checks `output/` directories, validates
upstream output -> downstream input handoffs, and inspects `output/check.md`.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

STAGE_RE = re.compile(r"^(\d{2})_([a-z0-9][a-z0-9_-]*)$")
BACKTICK_RE = re.compile(r"`([^`\n]+)`")


def discover_stages(root: Path) -> list[Path]:
    candidates = [p for p in root.iterdir() if p.is_dir() and STAGE_RE.match(p.name)]
    if not candidates and (root / "stages").is_dir():
        candidates = [p for p in (root / "stages").iterdir() if p.is_dir() and STAGE_RE.match(p.name)]
    return sorted(candidates, key=lambda p: p.name)


def extract_section(text: str, heading: str) -> str:
    m = re.search(rf"^##\s+{re.escape(heading)}\b.*$", text, re.I | re.M)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def parse_table_column0(section_text: str) -> list[str]:
    items = []
    for line in section_text.splitlines():
        s = line.strip()
        if not s.startswith("|") or set(s.replace("|", "").replace("-", "").replace(":", "").strip()) == set():
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not cells:
            continue
        first = cells[0].strip("`").strip()
        if first.lower() in {"file", "artifact", "name", "input", "output", ""}:
            continue
        if "{" in first or "}" in first:
            continue
        items.append(first)
    return items


def validate_pipeline(root: Path) -> dict[str, object]:
    root = root.resolve()
    stages = discover_stages(root)
    errors: list[str] = []
    warnings: list[str] = []
    stage_reports = []
    declared_outputs: dict[str, set[str]] = {}

    if not stages:
        return {
            "target": str(root),
            "stages": [],
            "handoffs": [],
            "errors": ["No numbered stage folders (NN_name/ or stages/NN_name/) found"],
            "warnings": [],
            "passed": False,
        }

    for st in stages:
        ctx = st / "CONTEXT.md"
        has_ctx = ctx.is_file()
        has_output_dir = (st / "output").is_dir()
        has_ref_dir = (st / "references").is_dir()
        check_file = st / "output" / "check.md"
        check_verdict = None
        if check_file.is_file():
            first_line = check_file.read_text(encoding="utf-8", errors="replace").splitlines()
            check_verdict = first_line[0].strip() if first_line else "empty"

        inputs_sec = process_sec = outputs_sec = ""
        outs: list[str] = []
        ins_raw = ""
        if not has_ctx:
            errors.append(f"{st.name}: missing CONTEXT.md stage contract")
        else:
            text = ctx.read_text(encoding="utf-8", errors="replace")
            inputs_sec = extract_section(text, "Inputs")
            process_sec = extract_section(text, "Process")
            outputs_sec = extract_section(text, "Outputs")
            ins_raw = inputs_sec
            if not inputs_sec.strip():
                errors.append(f"{st.name}: missing ## Inputs section")
            if not process_sec.strip():
                errors.append(f"{st.name}: missing ## Process section")
            if not outputs_sec.strip():
                errors.append(f"{st.name}: missing ## Outputs section")
            outs = parse_table_column0(outputs_sec)
            if not outs:
                # Fallback: backticked filenames in Outputs section
                outs = [Path(b).name for b in BACKTICK_RE.findall(outputs_sec) if "." in Path(b).name]

        if not has_output_dir:
            warnings.append(f"{st.name}: missing output/ directory")
        if check_verdict and check_verdict.lower().startswith("fail"):
            errors.append(f"{st.name}: check.md reports {check_verdict}")

        declared_outputs[st.name] = set(outs)
        stage_reports.append({
            "stage": st.name,
            "has_context": has_ctx,
            "has_inputs": bool(inputs_sec.strip()),
            "has_process": bool(process_sec.strip()),
            "has_outputs": bool(outputs_sec.strip()),
            "has_output_dir": has_output_dir,
            "has_references_dir": has_ref_dir,
            "declared_outputs": sorted(outs),
            "check_verdict": check_verdict,
            "_inputs_text": ins_raw,
        })

    # Validate consecutive handoffs (stage N -> stage N+1)
    handoffs = []
    for idx in range(len(stage_reports) - 1):
        prev_st = stage_reports[idx]
        next_st = stage_reports[idx + 1]
        prev_name = prev_st["stage"]
        next_name = next_st["stage"]
        ins_text = next_st["_inputs_text"]

        expected_from_prev = []
        for line in ins_text.splitlines():
            if prev_name in line:
                # Check table first column or backticked filename
                if line.strip().startswith("|"):
                    cols = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
                    if cols and cols[0] and "." in cols[0]:
                        expected_from_prev.append(Path(cols[0]).name)
                else:
                    for b in BACKTICK_RE.findall(line):
                        if prev_name in b and "." in Path(b).name:
                            expected_from_prev.append(Path(b).name)

        missing = [f for f in expected_from_prev if f not in declared_outputs[prev_name]]
        status = "pass" if not missing else "fail"
        if missing:
            errors.append(
                f"Broken handoff {prev_name} -> {next_name}: expects {', '.join(missing)}, "
                f"not declared in {prev_name} Outputs ({', '.join(sorted(declared_outputs[prev_name])) or 'none'})"
            )
        handoffs.append({
            "from": prev_name,
            "to": next_name,
            "expected": expected_from_prev,
            "missing": missing,
            "status": status,
        })

    for sr in stage_reports:
        sr.pop("_inputs_text", None)

    return {
        "target": str(root),
        "stages": stage_reports,
        "handoffs": handoffs,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def render_markdown(res: dict[str, object]) -> str:
    lines = [
        f"# FSP Pipeline Validation -- {Path(res['target']).name}",
        f"**Stages:** {len(res['stages'])} | **Status:** {'PASS' if res['passed'] else 'FAIL'}",
        "",
        "| Stage | CONTEXT | Inputs | Process | Outputs | output/ | check.md |",
        "|-------|---------|--------|---------|---------|---------|----------|",
    ]
    for s in res["stages"]:
        lines.append(
            f"| `{s['stage']}` | {'yes' if s['has_context'] else 'NO'} | "
            f"{'yes' if s['has_inputs'] else 'NO'} | {'yes' if s['has_process'] else 'NO'} | "
            f"{'yes' if s['has_outputs'] else 'NO'} | {'yes' if s['has_output_dir'] else 'no'} | "
            f"{s['check_verdict'] or '--'} |"
        )
    if res["handoffs"]:
        lines += ["", "## Handoffs", "| From | To | Status | Missing |", "|------|----|--------|---------|"]
        for h in res["handoffs"]:
            lines.append(f"| `{h['from']}` | `{h['to']}` | {h['status'].upper()} | {', '.join(h['missing']) or '--'} |")
    if res["errors"]:
        lines += ["", "## Errors"] + [f"- [FAIL] {e}" for e in res["errors"]]
    if res["warnings"]:
        lines += ["", "## Warnings"] + [f"- [WARN] {w}" for w in res["warnings"]]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Deterministic FSP v2 pipeline contract validator.")
    ap.add_argument("target", nargs="?", default=".", help="Pipeline root directory (default: .)")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if any errors are found")
    args = ap.parse_args(argv)

    target = Path(args.target)
    if not target.is_dir():
        print(f"error: not a directory: {target}", file=sys.stderr)
        return 2

    res = validate_pipeline(target)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(render_markdown(res))
    if args.strict and not res["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
