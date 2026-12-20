# Folder Structure Protocol (FSP v2)

**Agent-agnostic skills, deterministic Python validators, and playbooks for auditing, scaffolding, and running ICM five-layer workspaces.** Built on the [Interpretable Context Methodology (ICM)](https://doi.org/10.48550/arXiv.2603.16021) (Van Clief & McDermott, 2026) and packaged in the open [Agent Skills](https://agentskills.io) layout.

> **Not an official standard.** Opinionated scaffolding guided by [ICM](https://github.com/RinDig/Interpreted-Context-Methdology). The `X/16` and `X/18` rubrics and the 60/30/10 fix-priority heuristic (adapted from Van Clief's QQL Module 2) are practical engineering shortcuts, not empirical measurements. See [file-tree-audit/FSP-vs-ICM-Playbook.md](file-tree-audit/FSP-vs-ICM-Playbook.md) for exact attribution boundaries.

## What's in the Box

Five modular skills (`skills/`) + three zero-dependency Python 3 stdlib validators (`scripts/`):

```text
/folder-audit       -> Score any workspace (X/16 base, X/18 ICM), scan 14 anti-patterns, imprint rules
/pipeline-scaffold  -> Scaffold Pipeline, Room Hub, Record Library, or System Map
/run-stage          -> Execute one stage with scoped inputs (~8k-token target) + human review gate
/stage-review       -> Verify outputs, run checkpoints, write standardized output/check.md verdict
/validate-pipeline  -> Check Layer 2 contract handoffs & factory/product separation
```

| Script (`scripts/`) | Purpose |
|---|---|
| `fsp_audit.py` | Deterministic Layer 0/1 checks: line caps, `updated:` staleness, unrouted folders, broken links, case-folding collisions, M1/M2/M5 metrics (`--json`, `--strict`) |
| `fsp_validate.py` | Mechanical Layer 2 stage contract & handoff validator (`Inputs` -> `Outputs`, `output/` dirs, `check.md`) |
| `fsp_index.py` | Frontmatter/H1-driven `_index.md` generator (`--check` for CI freshness) |

## Cross-Agent Install

Copy any folder from `skills/` into your agent's skills directory:

| Agent | Skills Directory | Root Entry File |
|---|---|---|
| **Codex / Gemini CLI** | `~/.agents/skills/` or `.agents/skills/` | `AGENTS.md` (Gemini: `GEMINI.md` -> `@./AGENTS.md`) |
| **Claude Code** | `~/.claude/skills/` or `.claude/skills/` | `AGENTS.md` + 1-line `CLAUDE.md` (`@AGENTS.md`) |
| **Cursor / Copilot / Hermes** | Client's `skills/` directory | `AGENTS.md` |

## Quick Start

```bash
# 1. Run deterministic pre-audit on any repo or vault
python3 scripts/fsp_audit.py /path/to/project

# 2. Validate an ICM stage pipeline
python3 scripts/fsp_validate.py /path/to/pipeline --strict

# 3. Run FSP's own test suite + self-audit
python3 -m unittest discover -s tests -v
python3 scripts/fsp_audit.py . --strict
```

## Five-Layer Context Hierarchy & Four ICM Forms

```text
Layer 0: AGENTS.md (The Map)       -> Identity + routing (CLAUDE.md holds @AGENTS.md)
Layer 1: CONTEXT.md (The Rooms)    -> Workspace scope, key files, what to avoid
Layer 2: Stage Contracts           -> Exact Inputs, Process, Outputs, Review Checkpoint
Layer 3: References (The Factory)  -> Stable constraints: voice, style, schemas
Layer 4: Working (The Product)     -> Per-run artifacts: drafts, output/, dated audits
```

FSP v2 supports four structural forms -- never force a non-pipeline into `01_*/02_*` stages:
- **Pipeline** -- sequential numbered stages with Layer 2 handoffs.
- **Room Hub** -- non-sequential domain rooms and registries.
- **Record Library** -- same-shaped note shelves + generated `_index.md`.
- **System Map** -- impact/dependency maps for codebases and orgs.

## Repo Layout

```text
folder-structure-protocol/
├── AGENTS.md                 # Canonical Layer 0 router (<= 50 lines)
├── CLAUDE.md                 # 1-line pointer: @AGENTS.md
├── LICENSE                   # MIT
├── .github/workflows/ci.yml  # Runs unittest + self-dogfood fsp_audit.py --strict
├── skills/                   # 5 Agent Skills (progressive disclosure: SKILL.md + references/ + assets/)
├── scripts/                  # Zero-dependency Python 3 stdlib validators & indexer
├── tests/                    # Stdlib unittest suite for scripts/
├── file-tree-audit/          # Playbooks, ICM attribution doc, Excalidraw map, worked audits
└── index.html                # GitHub Pages landing page
```

## References

- Van Clief, J., & McDermott, D. (2026). Interpretable context methodology: Folder structure as agent architecture. *arXiv*. https://doi.org/10.48550/arXiv.2603.16021
- RinDig / Van Clief, J. (2026). *icm-architect* (reference Agent Skill for ICM workspaces, `AGENTS.md` pointers, progressive disclosure, and migration safety). https://github.com/RinDig/icm-architect
- Rajasekaran, P., Dixon, E., Ryan, C., & Hadfield, J. (2025). Effective context engineering for AI agents. Anthropic. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Lulla, J. L., et al. (2026). On the impact of AGENTS.md files on the efficiency of AI coding agents. *arXiv*. https://arxiv.org/abs/2601.20404
- Böckeler, B. (2026). Context engineering for coding agents. *martinfowler.com*. https://martinfowler.com/articles/exploring-gen-ai/context-engineering-coding-agents.html
- Hong, K., Troynikov, A., & Huber, J. (2025). Context rot: How increasing input tokens impacts LLM performance. Chroma Research. https://www.trychroma.com/research/context-rot
- Qodo. (2025). *State of AI code quality 2025*. https://www.qodo.ai/reports/state-of-ai-code-quality/

## License

MIT -- see [LICENSE](LICENSE).
