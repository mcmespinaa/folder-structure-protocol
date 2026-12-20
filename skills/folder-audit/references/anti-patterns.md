# FSP v2 Anti-Patterns Reference

Reference for `skills/folder-audit/SKILL.md`. Load during Step 4.

## Base Anti-Patterns (1--8)

| # | Anti-Pattern | Signal | Fix |
|---|-------------|--------|-----|
| 1 | **Oversized entry file** | `AGENTS.md` / `CLAUDE.md` > 50 non-blank lines | Move payload into room `CONTEXT.md` or `references/`; keep root as a routing map only. |
| 2 | **Missing routing table** | No `Task -> Go to -> Read` table in root entry file | Add a compact routing table pointing to each workspace/skill. |
| 3 | **Premature workspace sprawl** | 5+ workspaces scaffolded before real content exists | Collapse empty rooms; add a folder only when one exceeds ~10 files or mixes concerns. |
| 4 | **Personality over context** | `CONTEXT.md` describes agent persona instead of the work | Rewrite 80%+ to describe domain, inputs, constraints, and anti-patterns. |
| 5 | **Stale context** | Entry/context file > 42 days old on an active project (or undated) | Add `updated: YYYY-MM-DD` frontmatter and refresh against live tree. |
| 6 | **Flat dump** | 10+ files at one folder level with no grouping | Group into typed rooms or archive dated per-run files. |
| 7 | **Built before used** | Elaborate skills/scripts with zero real work product | Pause tooling; ship 2--3 real runs first, then extract skills from friction. |
| 8 | **Monolithic context loading** | All instructions in one mega-prompt or single file | Split into Layer 0 router + Layer 1 rooms + Layer 3 references loaded on demand. |

## ICM Pipeline Anti-Patterns (9--14)

| # | Anti-Pattern | Signal | Fix |
|---|-------------|--------|-----|
| 9 | **Monolithic stage** | 8+ Process steps or 5+ outputs in one stage | Split into two single-responsibility stages with a review gate between them. |
| 10 | **Missing output folders** | Stages write artifacts to root or arbitrary paths | Create `output/` per stage and declare exact filenames in `## Outputs`. |
| 11 | **Mixed reference & working** | Dated outputs inside `references/` or configs inside `output/` | Separate Layer 3 (stable factory) from Layer 4 (per-run product). |
| 12 | **No Inputs table** | Stage `CONTEXT.md` lacks exact backticked input paths | Add an `## Inputs` table splitting Layer 3 (reference) vs. Layer 4 (working). |
| 13 | **Forward dependency** | Stage N reads from stage N+2 or skips a stage | Reorder stages or pass required data cleanly through stage N+1. |
| 14 | **Over-staged** | 3+ consecutive stages with only 1--2 trivial steps each | Merge adjacent trivial stages; 3 solid stages beat 7 thin ones. |
