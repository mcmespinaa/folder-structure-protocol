---
updated: YYYY-MM-DD
---

# {Project Name}

{2-3 sentences: what this project is, who it serves, and what lives here.}

## Workspaces

| Folder | Purpose | Read/Write |
|--------|---------|------------|
| `{folder-1}/` | {What lives here} | Read-write |
| `{folder-2}/` | {Stable references / templates} | Read-only |

## Routing Table

| Task | Go to | Read |
|------|-------|------|
| {Common task 1} | `{folder-1}/` | `CONTEXT.md` |
| {Common task 2} | `{folder-2}/` | `{key-file.md}` |

## Naming Conventions

- **Entry file:** `AGENTS.md` (canonical); `CLAUDE.md` holds `@AGENTS.md`; `GEMINI.md` holds `@./AGENTS.md`
- **Room contracts:** `CONTEXT.md` (one per workspace)
- **{Type}:** `{pattern}`

## Rules

- Read this file first; load only the room or reference needed for the current task.
- Keep this file under 50 non-blank lines; move detail down into room `CONTEXT.md` files.
