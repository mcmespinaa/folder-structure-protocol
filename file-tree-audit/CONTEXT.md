---
updated: 2026-12-20
---

# File-Tree Audit -- Context

Methodology playbooks, entry-file templates, and worked audit reports for the Folder Structure Protocol (FSP v2). Audits score projects against the ICM five-layer context hierarchy: base audit covers Layers 0--1 + Tools (`X/16`); extended ICM covers Layers 2--4 (`X/18`).

## What Happens Here

1. Run deterministic pre-audit: `python3 scripts/fsp_audit.py <target>`
2. Run `skills/folder-audit/SKILL.md` to classify the structural form (Pipeline, Room Hub, Record Library, or System Map) and produce a graded report in `audits/`
3. Imprint concise `## Structure Rules` guardrails into the target's `AGENTS.md` (with approval)
4. Use `skills/pipeline-scaffold/`, `skills/run-stage/`, `skills/stage-review/`, and `skills/validate-pipeline/` for staged workflows

## Key Files

- `Playbook - Folder Architecture Evaluation.md` -- Full methodology, scoring rationale, and 60/30/10 prioritization
- `Template - Entry File.md` -- Canonical Layer 0 entry file template and gates
- `FSP-vs-ICM-Playbook.md` -- FSP vs. ICM paper attribution boundaries and combined playbook
- `FSP-skill-map.excalidraw` -- Skill lifecycle diagram
- `audits/` -- Worked example audit reports (`audit-{project}-YYYY-MM-DD.md`)
- `archive/` -- Historical notes (including `brief.md`)

## What to Avoid

- Auditing without running `fsp_audit.py` (or a file-tree snapshot) first
- Forcing non-pipeline projects into `01_*/02_*` stage folders
- Scoring Tools as a penalty on greenfield projects (use `N/A`)
- Recommending more tooling when the underlying folder structure is broken
