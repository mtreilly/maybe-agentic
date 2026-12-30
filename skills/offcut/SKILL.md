---
name: offcut
description: Author, lint, and query path-scoped `.offcut/contracts.toml` invariants, resolve unfamiliar errors, and maintain the local Offcut contract store. Use when capturing a real repo trap into `.offcut/contracts.toml`, trimming subsystem rules out of `AGENTS.md`, or inspecting Offcut telemetry and garbage collection.
---

# Offcut

Manage local repo contracts (`.offcut/contracts.toml`) and query pinned dependency or workspace APIs through Offcut's MCP tools (`offcut_*`) or CLI (`offcut`).

## Rules

- **Never silently edit `.offcut/contracts.toml` during unrelated work.** Only draft or edit contract notes when the user asks or after confirming a genuine, recurring repo trap. Do not record one-off typos, style preferences, or facts already enforced cleanly by a compiler or linter.
- **Keep every `fact` at or under 240 characters.** Offcut truncates facts longer than 240 chars at ingest. Split multi-part invariants into separate atomic `[[notes]]` entries instead of cramming several rules into one note.
- **Scope subsystem rules with `path_globs`.** Use repo-relative globs (for example `["daemon/federation/**"]`, `["server-rust/crates/db/**"]`) with no leading `/` or `~/`. Leave `path_globs` empty only for a rare rule that applies to almost every task in the repository.
- **Always validate with `offcut lint`.** Run `offcut lint` after editing `.offcut/contracts.toml` and fix every reported issue before committing.
- **Keep private rules out of `global.db`.** Repo contracts belong in `<repo>/.offcut/contracts.toml` with `knowledge_class = "private-org"` so Offcut routes them strictly to the repo's `overlay.db`.

## Authoring a contract note

```toml
[[artifacts]]
ecosystem = "repo"
name = "<repo-name>"
version = "local"
knowledge_class = "private-org"

[[notes]]
target = "repo:<repo-name>@local"
kind = "repo_override"
severity = 3
knowledge_class = "private-org"
fact = "Concrete invariant in <=240 chars."
fix = "One-line concrete action or replacement."
path_globs = ["path/to/subsystem/**"]
trust = "human-authored"
```

Checklist before writing:
1. Check existing entries in `<repo>/.offcut/contracts.toml` to avoid duplicates.
2. Verify every glob matches real paths in the repository (relative to the Git root).
3. Keep `severity = 3` for hard invariants that break builds, security, or data integrity, and `severity = 2` for secondary guardrails.
4. Run `offcut lint <repo>` (must exit 0 with 0 issues).
5. Spot-check matching and unrelated files with `offcut push file-open <file> --workspace <repo>`.

## Querying and maintenance

| MCP tool | Purpose | CLI equivalent |
| --- | --- | --- |
| `offcut_delta` | Active repo overrides and breaking deltas. Pass `path` (file or directory) to filter `path_globs`-scoped notes. | `offcut delta [pkg]` |
| `offcut_resolve_error` | Reverse-match compiler or runtime error text against local scars and deltas. | `offcut resolve-error --text "..."` |
| `offcut_find` / `offcut_get` / `offcut_slice` | Search and slice pinned package or workspace symbols within a token budget. | `offcut find`, `offcut get`, `offcut slice` |
| `offcut_push` | Test `startup` or `file-open` push output for a workspace. | `offcut push startup`, `offcut push file-open <file>` |

Maintenance commands:

```sh
offcut lint                                  # validate <repo_root>/.offcut/contracts.toml
offcut report --all-workspaces --days 7      # silence rate, p50/p99 latency, calibration
offcut gc --dry-run                          # preview shard, dead-worktree, overlay, and lock cleanup
offcut gc                                    # reclaim orphaned overlays and dead worktree refs
```
