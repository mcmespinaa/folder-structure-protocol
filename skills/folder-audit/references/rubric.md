# FSP v2 Scoring Rubrics & Structural Metrics

Reference for `skills/folder-audit/SKILL.md`. Load during Steps 3--5.

## 1. Base Architecture Rubric (X/16)

Grading: **A** = 15--16 · **B** = 10--14 · **C** = 6--9 · **F** = 0--5

### Layer 0 -- The Map (`AGENTS.md` / `CLAUDE.md`) -- X/6

| # | Criterion | Check |
|---|-----------|-------|
| 1 | Root entry file exists | `AGENTS.md` (preferred) or `CLAUDE.md` at project root |
| 2 | Length under cap | <= 50 non-blank lines (60 hard cap in automated checks) |
| 3 | Routing table present | Minimum columns: `Task` / `Go to` / `Read` |
| 4 | Naming conventions defined | Explicit patterns per file type (not "follow existing") |
| 5 | Identity section | 2--3 sentences: what the project is and who it serves |
| 6 | Read-only folders marked | Reference, assets, vendor, or mirrored dirs clearly labeled |

*(Bonus best practice: `AGENTS.md` as canonical entry + 1-line `@AGENTS.md` pointer in `CLAUDE.md` and `@./AGENTS.md` in `GEMINI.md`, plus `updated: YYYY-MM-DD` frontmatter.)*

### Layer 1 -- The Rooms (`CONTEXT.md`) -- X/6

Score each major workspace folder 0--6, then average and round:

| # | Criterion | Check |
|---|-----------|-------|
| 1 | `CONTEXT.md` exists | One per major workspace folder |
| 2 | Concise length | <= 80 lines (<= 60 non-blank preferred) |
| 3 | Describes the work (80%+) | Domain, audience, constraints -- not agent personality |
| 4 | Includes "What to Avoid" | Explicit anti-patterns or guardrails |
| 5 | Fresh | Updated within project's active window (<= 42 days if active) |
| 6 | Lists key files | Points to important files/subfolders inside the room |

### Tools -- X/4 (or N/A on new projects)

| # | Criterion | Check |
|---|-----------|-------|
| 1 | Born from friction | Built after repeated manual steps, not speculatively |
| 2 | Scoped to workspaces | Loaded only where needed, not dumped globally |
| 3 | Markdown orchestration | Sequencing/routing in markdown; deterministic scripts only for mechanical checks/transforms |
| 4 | Anti-fragile | Model upgrades simplify rather than break the setup |

---

## 2. Structural Metrics (M1--M5)

Compute via `python3 scripts/fsp_audit.py <path>` whenever a shell is available:

| Metric | Formula | Ideal |
|--------|---------|-------|
| **M1 Depth Ratio** | Max folder depth / top-level folders | 2--4 |
| **M2 File Density** | Avg files per folder | 3--10 |
| **M3 Naming Consistency** | % of files following folder naming convention | > 80% |
| **M4 Convention Coverage** | % of file types with declared naming rule | 100% |
| **M5 Context-to-Content** | Context files / total content files | 5--15% |

---

## 3. Extended ICM Pipeline Rubric (X/18, Conditional)

Run only when numbered stages (`01_*/`, `stages/01_*/`) exist.
Grading: **A** = 16--18 · **B** = 11--15 · **C** = 6--10 · **F** = 0--5

### Stage Contracts (Layer 2) -- X/6

| # | Criterion | Check |
|---|-----------|-------|
| 1 | Stage `CONTEXT.md` exists | One per numbered stage folder |
| 2 | Inputs table present | Exact backticked paths labeled Layer 3 (reference) vs. Layer 4 (working) |
| 3 | Process section defined | 3--7 numbered instructions (not vague prose) |
| 4 | Outputs section defined | Exact filenames and destination (`-> output/`) |
| 5 | Single responsibility | One job per stage (e.g., research OR scripting, not both) |
| 6 | Scoped context | Loads only declared inputs (~8k-token step budget) |

### Reference / Working Separation (Layers 3--4) -- X/6

| # | Criterion | Check |
|---|-----------|-------|
| 1 | Reference folders exist | `references/`, `_shared/`, or `_config/` present |
| 2 | Output folders exist | `output/` directory per stage |
| 3 | Reference files are stable | No dated per-run outputs mixed into reference dirs |
| 4 | Output files are per-run | No stable configs mixed into `output/` |
| 5 | Inputs distinguish layers | Contract labels reference vs. working inputs |
| 6 | Factory configured once | Shared settings (`_config/`, `_shared/`, or `setup/`) separated from runs |

### Pipeline Architecture -- X/6

| # | Criterion | Check |
|---|-----------|-------|
| 1 | Stages are numbered | Zero-padded numeric prefixes encode execution order |
| 2 | File-based handoffs | Stage N `output/` feeds stage N+1 `Inputs` |
| 3 | No stage reads everything | Context remains scoped per stage |
| 4 | Review gates exist | Human, script, or small-model check (`check.md`) at every boundary |
| 5 | Incremental re-run | Stage N can re-run without re-running stages 1..N-1 |
| 6 | Self-documenting | Reading `CONTEXT.md` files top-to-bottom explains the full workflow |
