---
name: folder-audit
description: "Evaluates any project's folder architecture against the ICM five-layer context hierarchy (Pipeline, Room Hub, Record Library, or System Map). Runs deterministic Python checks first (fsp_audit.py), then scores Layer 0-1 + Tools (X/16) and extended ICM (X/18), scans 14 anti-patterns, imprints structure rules, and guards safe restructuring. Use when auditing, scoring, onboarding an AI agent, or restructuring a folder, repo, or vault."
license: MIT
---

# Folder Architecture Audit Skill (FSP v2)

Evaluates a project folder against the ICM five-layer context hierarchy and produces an evidence-backed, graded audit report (`X/16` base; `X/18` extended ICM). Works across any agent (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`).

## Progressive Disclosure

Load detail files only at the step that needs them:
- Scoring rubrics & metrics: [references/rubric.md](references/rubric.md)
- 14 anti-patterns & fixes: [references/anti-patterns.md](references/anti-patterns.md)
- Safe migration / restructure gates: [references/migration-safety.md](references/migration-safety.md)
- Blank starters: [assets/templates/](assets/templates/)

## Procedure

### Step 1: Run Deterministic Pre-Audit (Required if shell available)

Run `fsp_audit.py` first so objective counts (line caps, `updated:` staleness, broken links, unrouted folders, case-folding collisions, structural metrics) come from code rather than LLM estimation:

```bash
python3 scripts/fsp_audit.py <project-path>
```

If no shell or script is available, snapshot the tree manually (excluding `node_modules/`, `.git/`, `dist/`, `build/`, `__pycache__/`, `.DS_Store`) and check hidden skill dirs (`skills/`, `.claude/skills/`).

### Step 2: Classify Structural Form

Before scoring, identify which ICM form fits the target (do NOT force non-pipelines into `01_*/02_*` stages):
- **Pipeline:** sequential numbered stages (`01_*/`, `02_*/`, or `stages/`) with Layer 2 contracts.
- **Room Hub:** non-sequential domain rooms + registries (e.g., HQ governance, monorepo docs, PM brain).
- **Record Library / Knowledge Bundle:** shelves of same-shaped notes + generated `_index.md` + source provenance.
- **System / Context Map:** nouns, verbs, and impact indexes for a codebase or org.

If the whole job fits in a single prompt or single file, recommend keeping it flat -- do not over-scaffold.

### Step 3: Score Base Architecture (X/16)

Read [references/rubric.md](references/rubric.md) and score using evidence from Step 1:
- **Layer 0 (The Map -- `AGENTS.md` / `CLAUDE.md`):** `X/6`
- **Layer 1 (The Rooms -- `CONTEXT.md`):** `X/6` (averaged across major workspaces)
- **Tools (skills, scripts, playbooks):** `X/4` (or `N/A` on new projects without repeated friction)

### Step 4: Scan Anti-Patterns & Structural Metrics

Read [references/anti-patterns.md](references/anti-patterns.md):
- Check all **8 base anti-patterns** (plus **6 ICM anti-patterns** if stages exist).
- Cross-check metrics (`M1`--`M5`) against `fsp_audit.py` output. Every score of `1` or `0` must match concrete evidence and anti-pattern flags.

### Step 5: Extended ICM Assessment (Conditional -- X/18)

Run only when numbered stage folders (`01_*/`, `stages/01_*/`) exist; otherwise record `ICM Pipeline: Not detected (Form: <form>)`.
- Score **Stage Contracts (X/6)**, **Reference/Working Separation (X/6)**, and **Pipeline Architecture (X/6)** per [references/rubric.md](references/rubric.md).
- If a shell is available, run `python3 scripts/fsp_validate.py <project-path>` to verify handoffs mechanically.

### Step 6: Generate Graded Report

Use [assets/templates/audit-report.md](assets/templates/audit-report.md). Order the **Top 3 Fixes** by the 60/30/10 priority rule: **structure (60%) -> routing (30%) -> AI tuning (10%)**.

### Step 7: Imprint Structure Rules (Ask First)

If the project scored below **A (15--16)**, offer to append or refresh a `## Structure Rules` guardrail block (< 30 lines, dated) in the target's canonical entry file (`AGENTS.md`, or `CLAUDE.md` if not migrated yet). Never write without user approval.

### Step 8: Restructure Safely (Only if Requested)

If the user asks to reorganize files based on the audit, read and enforce [references/migration-safety.md](references/migration-safety.md):
1. Check internal AND external referrers (other repos, LaunchAgents/cron, MCP configs).
2. Check case-folding collisions (`CONTEXT.md` vs. `context.md`).
3. Present a migration approval table before moving a single file.
4. Copy -> verify file count & SHA-256 parity -> remove original.

### Step 9: Walk Test & Skill Escalation

- **Walk test:** Confirm a cold agent with zero memory can answer *where am I?*, *where do I go?*, and *what is the current status?* from `AGENTS.md` plus at most two reads.
- **Skill escalation:** Recommend creating a skill only when repeated manual friction is observed (never auto-create skills).

## What NOT to Penalize

- No tools on a new project (premature tooling is worse than none).
- 1--2 workspaces on a small project, or 2--3 stages in a focused pipeline.
- Deterministic helper scripts (`scripts/`, `_tools/`) for mechanical work (ICM endorses scripts for fetching, validating, indexing; only agent orchestration belongs in markdown).
- Non-pipeline projects lacking `01_*/02_*` stage folders.
