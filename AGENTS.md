---
updated: 2026-12-20
---

# Folder Structure Protocol (FSP v2)

Agent-agnostic skills, deterministic Python validators, and playbooks for auditing, scaffolding, and running ICM five-layer workspaces across any AI coding agent.

## Workspaces

| Folder | Purpose | Read/Write |
|--------|---------|------------|
| `skills/` | Open `agentskills.io` skill suite (5 chained skills) | Read-only (method) |
| `scripts/` | Zero-dependency Python 3 stdlib validators & indexers | Read-only (tools) |
| `tests/` | Stdlib `unittest` suite for all validators | Read-write |
| `file-tree-audit/` | Methodology playbooks, templates, worked audits | Read-write |

## Routing Table

| Task | Go to | Read |
|------|-------|------|
| Audit any folder's ICM structure | `skills/folder-audit/` | `SKILL.md` (run `scripts/fsp_audit.py` first) |
| Scaffold a Pipeline, Room Hub, Library, or System Map | `skills/pipeline-scaffold/` | `SKILL.md` |
| Execute one stage with scoped inputs & token cap | `skills/run-stage/` | `SKILL.md` |
| Verify stage outputs & write `check.md` verdict | `skills/stage-review/` | `SKILL.md` |
| Validate contract chains & handoff paths | `skills/validate-pipeline/` | `SKILL.md` (run `scripts/fsp_validate.py`) |
| Run deterministic checks / regenerate `_index.md` | `scripts/` | `fsp_audit.py`, `fsp_validate.py`, `fsp_index.py` |
| Read methodology, ICM attribution, or past audits | `file-tree-audit/` | `CONTEXT.md` |

## Naming Conventions

- **Entry files:** `AGENTS.md` (canonical); `CLAUDE.md` holds `@AGENTS.md`; `GEMINI.md` holds `@./AGENTS.md`
- **Room / stage contracts:** `CONTEXT.md` (one per workspace or stage)
- **Stage folders:** `NN_kebab-name/` (zero-padded, e.g. `01_research/`)
- **Audit reports:** `audit-{project-name}-YYYY-MM-DD.md`
- **Skills:** `skills/{skill-name}/SKILL.md` (+ optional `references/`, `assets/templates/`)

## Rules

- Read this file first on every new session; never duplicate facts across entry files.
- Fix priority: structure (60%) > routing (30%) > AI tuning (10%).
- Run `python3 -m unittest discover -s tests` and `python3 scripts/fsp_audit.py .` before committing.
