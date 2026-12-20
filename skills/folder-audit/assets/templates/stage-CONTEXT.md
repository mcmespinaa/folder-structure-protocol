# Stage {NN}: {Stage Name}

{One sentence: the single job this stage performs.}

## Inputs

| File | Source | Layer | Purpose |
|------|--------|-------|---------|
| `{voice-or-rules.md}` | `_config/` | 3 (reference) | Constraints to embody (do not copy verbatim) |
| `{upstream-output.md}` | `{NN-1}_{prev}/output/` | 4 (working) | Per-run material to transform |

Do NOT load: other stages' references, earlier runs, or unrelated workspaces. Target step budget: <= 8,000 tokens.

## Process

1. Verify every declared input exists and is non-empty; stop and report if missing.
2. {Core transformation step}
3. {Quality / formatting step}

## Outputs

| File | Destination | Format |
|------|-------------|--------|
| `{artifact.md}` | `output/` | Markdown |

## Review Checkpoint

Before advancing to the next stage, verify (or write `output/check.md` with first line `pass` / `fail: <reason>`):
- [ ] All Layer 3 constraints reflected without copying rules verbatim
- [ ] Every claim/item traces back to a Layer 4 input
- [ ] Exact filename matches next stage's `Inputs` table
