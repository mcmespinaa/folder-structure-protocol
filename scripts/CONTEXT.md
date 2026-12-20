---
updated: 2026-12-20
---

# scripts/ -- Deterministic FSP v2 Validators

Zero-dependency Python 3 standard-library scripts. Can be run directly from this repo or copied into any workspace's `_tools/` folder.

## Key Files

- `fsp_audit.py` -- deterministic Layer 0/1 auditor (line caps, `updated:` staleness, unrouted folders, broken local markdown links, case-folding collisions, structural metrics M1/M2/M5).
- `fsp_validate.py` -- Layer 2 stage contract & handoff validator (`Inputs` -> `Outputs` matching, `output/` dirs, `check.md` verdicts).
- `fsp_index.py` -- frontmatter/H1-driven `_index.md` generator (supports `--check` in CI).

## What to Avoid

- Never add third-party PyPI dependencies -- every script must run with bare `python3`.
- Never put agent orchestration logic in scripts -- scripts perform deterministic mechanical checks only.
