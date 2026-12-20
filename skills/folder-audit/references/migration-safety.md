# Safe Migration & Restructure Gates

Reference for `skills/folder-audit/SKILL.md`. Load during Step 8 whenever moving, renaming, or archiving existing files.

## 1. Classify Before Moving

Assign every file in scope to one of five roles:
- **Catalog:** identity & routing (`AGENTS.md`, `_index.md`; existing `CLAUDE.md`/`GEMINI.md` becomes a 1-line pointer once migrated).
- **Contract:** how a room or stage works (`CONTEXT.md`).
- **Factory (Layer 3):** stable reference (`references/`, `_shared/`, `_config/`).
- **Product (Layer 4):** per-run artifacts (`output/`, dated `archive/`).
- **Dead:** stale, duplicated, or superseded -> propose `_archive/`, never delete silently.

## 2. Check All Referrers (Internal + External)

Apparent disuse is not proof. Before proposing a move:
- Search internal markdown links and relative `../` paths.
- Check symlinks and scripts inside the repo.
- **Ask the owner about external consumers** that cannot be seen in the tree: other repos, LaunchAgents/cron jobs, GitHub Actions, Obsidian Sync, or MCP server configs that hardcode paths.
- A file with a live referrer is held, or moved only if every referrer is updated in the same change.

## 3. Check Case-Folding Collisions (macOS & Windows)

On case-insensitive filesystems (APFS/NTFS), renaming or creating `CONTEXT.md` silently overwrites an existing `context.md`. Run `python3 scripts/fsp_audit.py <path>` (which flags case-folding collisions automatically) and surface any hit at the approval gate.

## 4. Approval Table Gate (Mandatory)

Present the full migration map and wait for explicit owner approval before touching disk:

| Old Path | New Path | Role | Referrers Found | Action |
|----------|----------|------|-----------------|--------|
| `old/path.md` | `new/path.md` | Factory | `AGENTS.md` | Copy -> verify -> remove + update link |

## 5. Copy, Verify, Then Remove

1. Confirm the workspace is git-tracked (clean commit) or backed up first.
2. Copy files to their new destinations.
3. Verify parity: file count and SHA-256 hash match (`shasum -a 256`).
4. Remove originals and update every referrer in the same change.
5. Re-run `python3 scripts/fsp_audit.py <path>` and perform the cold-start **walk test**.
