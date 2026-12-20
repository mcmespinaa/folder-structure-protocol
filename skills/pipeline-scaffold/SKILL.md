---
name: pipeline-scaffold
description: "Scaffolds an ICM workspace from a domain description: Pipeline (numbered stages with Layer 2 contracts), Room Hub (non-sequential domain rooms), Record Library (same-shaped shelves + generated index), or System Map. Includes anti-overengineering gate and vendor-neutral AGENTS.md entry. Use when: setting up a new staged workflow, creating a workspace, scaffolding an ICM structure."
license: MIT
---

# Pipeline Scaffold Skill

Creates a new ICM (Interpretable Context Methodology) pipeline — a sequential, human-reviewed AI workflow built from numbered stage folders and file-based handoffs.

## Trigger

Use this skill when:
- The user asks to create, scaffold, or set up a new pipeline or staged workflow
- The user says "new pipeline", "scaffold stages", "create workflow", "set up ICM", "build a pipeline for X"
- The user wants to convert an existing process into a staged folder structure

## Procedure

### Step 1: Gather Domain Description & Pick the Right ICM Form

Ask the user for:
- **Domain/purpose** -- What does this workspace produce or manage?
- **Workflow shape** -- Choose the smallest ICM form that fits (do NOT force non-pipelines into numbered stages):
  - **One-file / One-prompt (No workspace):** If the job fits in a single saved prompt or single doc, say so and stop -- do not over-scaffold.
  - **Pipeline:** Sequential steps where stage N output feeds stage N+1 input (`01_*/`, `02_*/`, each with `CONTEXT.md`, `references/`, `output/`). Default to 3--5 stages.
  - **Room Hub:** Non-sequential domains/registries (e.g., org governance, PM brain, multi-service repo) -- named room folders + `CONTEXT.md` each + root `AGENTS.md` (no `01_*/` prefixes).
  - **Record Library / Knowledge Bundle:** Shelves of same-shaped notes + frontmatter + `_tools/fsp_index.py` generated `_index.md`.
  - **System Map:** Nouns, verbs, and impact indexes for a codebase later agents will edit.

If the user gives a vague request, infer the form and 3--5 stages/rooms and confirm before writing files. Do NOT proceed without at least a domain name and confirmed form.

### Step 2: Determine Pipeline Root

Confirm the target directory. Options:
- Current project root (default)
- A subdirectory (e.g., `workspaces/podcast-pipeline/`)
- A new directory (create it)

If the target already contains numbered stage folders, warn the user and ask whether to overwrite or create alongside.

### Step 3: Generate Stage Folder Structure

For each stage, create:

```
{NN}_{stage-name}/
  CONTEXT.md        # Stage contract (Step 4)
  references/       # Layer 3: stable reference material (empty)
  output/           # Layer 4: working artifacts (empty)
```

Stage numbering: `01_`, `02_`, etc. Use snake_case for stage names. Zero-pad to two digits.

**Layout note:** FSP scaffolds stage folders at the pipeline root by default. The ICM paper's canonical layout (Fig. 2) nests them under a `stages/` directory and adds optional `shared/` and `setup/` folders. Both layouts are valid — all FSP skills detect both. If the user asks for the canonical ICM layout, nest under `stages/`.

Also create:
- `_config/` at the pipeline root — for workspace-wide settings (voice, style, brand). Include an empty placeholder `README.md` explaining its purpose.
- Root `CONTEXT.md` — pipeline-level routing (Step 5)

### Step 4: Write Stage Contracts

Each stage's `CONTEXT.md` must follow this format exactly:

```markdown
# Stage {NN}: {Stage Name}

{One sentence: what this stage does and why it exists.}

## Inputs

| File | Source | Layer | Purpose |
|------|--------|-------|---------|
| {file} | {path or previous stage output/} | 3=reference / 4=working | {why this file is needed} |

## Process

1. {First instruction}
2. {Second instruction}
3. {Third instruction}

## Outputs

| File | Destination | Format |
|------|-------------|--------|
| {file} | output/ | {markdown, JSON, etc.} |

## Review Checkpoint

Before advancing to the next stage, verify:
- [ ] {First check}
- [ ] {Second check}
```

**Rules for writing contracts:**
- Inputs table must label every file as Layer 3 (reference — internalize as constraints) or Layer 4 (working — process as input)
- When only part of a file matters, name the relevant section(s) in the Purpose column (ICM scopes inputs to sections, not just whole files)
- Process section should have 3-7 instructions. If it needs more, the stage is too broad — split it.
- Outputs section names exact files, not "whatever was produced"
- Review Checkpoint gives the human concrete things to verify before advancing
- First stage's Inputs will mostly be Layer 3 (references, config) plus the user's raw input
- Subsequent stages' Inputs should reference the previous stage's `output/` directory

### Step 5: Generate Root CONTEXT.md

The pipeline-level context file routes across stages:

```markdown
# {Pipeline Name}

{2-3 sentences: what this pipeline produces, who it's for, what makes it different from doing this manually.}

## Stage Overview

| Stage | Name | Reads From | Writes To |
|-------|------|-----------|-----------|
| 01 | {name} | _config/, user input | 01_{name}/output/ |
| 02 | {name} | 01_{name}/output/ | 02_{name}/output/ |
| ... | ... | ... | ... |

## How to Run

1. Place your input material in `01_{first-stage}/references/` or as specified in its contract
2. Run each stage sequentially using `/run-stage`
3. Review output at each stage boundary before advancing
4. Use `/stage-review` to verify readiness before moving on
5. Use `/validate-pipeline` to check the full contract chain

## Conventions

- Stage folders use `{NN}_{name}/` format
- Each stage has `references/` (stable) and `output/` (per-run)
- Files in `_config/` apply to all stages
- Output of stage N is input to stage N+1 — never skip stages
```

### Step 6: Verify Structure

After generating all files, run a file tree of the pipeline root and display it to the user:

```bash
find {pipeline-root} -not -name '.DS_Store' | sort
```

Confirm the structure looks correct before finishing.

### Step 7: Suggest Next Steps

Tell the user:
1. Add reference material to `_config/` and stage-specific `references/` folders
2. Review and customize each stage's CONTEXT.md contract
3. Run `/validate-pipeline` to verify the contract chain is consistent
4. Start execution with `/run-stage 01`

## What NOT to Generate

- Do not create output files (those come from execution)
- Do not pre-populate references with placeholder content
- Do not create more than 8 stages without explicit user confirmation
- Do not create skills or playbooks -- the structure comes first, skills come from friction
- For standalone workspaces, scaffold `AGENTS.md` + 1-line `CLAUDE.md` (`@AGENTS.md`) from `skills/folder-audit/assets/templates/`; for a sub-pipeline inside an existing repo, add a root `CONTEXT.md` and register it in the repo's `AGENTS.md` instead of creating a duplicate root entry file.

## Stage Contract Template

For reference, the canonical stage contract format:

```markdown
# Stage {NN}: {Stage Name}

{Purpose sentence.}

## Inputs

| File | Source | Layer | Purpose |
|------|--------|-------|---------|
| voice-guide.md | _config/ | 3 | Writing style and tone constraints |
| research-output.md | 01_research/output/ | 4 | Raw research to transform into script |

## Process

1. Read all Layer 3 inputs — internalize as constraints (do not copy, embody)
2. Read all Layer 4 inputs — these are the material to process
3. {Domain-specific instruction}
4. Write output to the Outputs location

## Outputs

| File | Destination | Format |
|------|-------------|--------|
| script-draft.md | output/ | Markdown with scene headers |

## Review Checkpoint

Before advancing to the next stage, verify:
- [ ] Output follows voice guide constraints
- [ ] All source material from research was addressed
- [ ] No hallucinated facts — everything traces to an input
```
