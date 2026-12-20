# Folder Architecture Audit: folder-structure-protocol (FSP v2)
**Date:** 2026-12-21
**Path:** `/path/to/folder-structure-protocol`
**Detected Form:** `room-hub`

## Scores

| Layer | Score | Max | Grade |
|-------|-------|-----|-------|
| Layer 0 (Map) | 6 | 6 | A |
| Layer 1 (Rooms) | 6 | 6 | A |
| Tools | 4 | 4 | A |
| **Total** | **16** | **16** | **A** |

## Deterministic Pre-Audit (`scripts/fsp_audit.py . --strict`)

- **Status:** PASS (0 errors, 0 warnings)
- **Entry file:** `AGENTS.md` (32 non-blank lines, `updated: 2026-12-20`) + 1-line `CLAUDE.md` (`@AGENTS.md`)
- **Broken local links:** 0
- **Case-folding collisions:** 0
- **Unit tests:** 7/7 passing (`python3 -m unittest discover -s tests -v`), enforced in `.github/workflows/ci.yml`

## Structural Metrics

| Metric | Value | Ideal | Status |
|--------|-------|-------|--------|
| M1 Depth Ratio | 1.0 | 2--4 | OK (compact skill library) |
| M2 File Density | 2.27 | 3--10 | OK (focused rooms) |
| M5 Context-to-Content | 13.3% | 5--15% | OK |

## Summary

FSP v2 self-dogfoods its own Layer 0/1 conventions, progressive disclosure (`skills/folder-audit/references/` + `assets/templates/`), and zero-dependency Python 3 validators in CI on every push and pull request.
