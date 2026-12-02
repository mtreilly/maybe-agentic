---
name: systems-feel-audit
description: Audit a codebase across systems reliability and interaction-feel lenses (deadlock freedom, coyote time, hitstop, impact frame, perceived latency, optimistic UI, graceful degradation, progressive disclosure, information scent, silent state coercion, input buffering, idempotency, and cancelability) using parallel surface-partitioned subagents, then optionally fix findings in isolated worktrees. Use when auditing product feel, resilience, concurrency, or end-to-end UX across a repository.
---

# Systems & Feel Audit

Audit a repository by pairing **hard systems invariants** (deadlock freedom, idempotency, cancelability, honest error states) with **game-feel and information-architecture craft** (coyote time, input buffering, hitstop, impact frames, perceived latency, optimistic UI, progressive disclosure, information scent). This vocabulary breaks generic code-review autopilot and exposes timing cliffs, lost wakeups, polling races, false-zero coercion, and UX dead-ends across backend, CLI, web, and agent/SDK surfaces.

Read [references/factor-lens-table.md](references/factor-lens-table.md) before briefing research workers so every term translates concretely to non-game codebases.

## Operating defaults

- **Report-only by default:** Complete Phases 0–2 and stop with a prioritized plan unless the user explicitly asks to implement fixes.
- **Partition by surface, never by factor:** Splitting agents by factor causes N workers to reread the same files and produce padded "N/A" filler. Split by disjoint architectural surfaces so each worker builds deep context and maps 1:1 onto isolated worktrees if implementation is requested.
- **Evidence or cut:** Every finding must cite an exact `file:line`, concrete trigger condition, impact, and specific fix. Drop speculative advice ("consider caching") and forced analogies.
- **Preserve local idioms:** Require research passes to record strong existing patterns (shared table helpers, inline arming buttons, single-actor loops, retry helpers) so fixes extend existing abstractions instead of inventing competing ones.
- **Model/effort matching (when the harness supports it):** Use a faster/medium-effort configuration for read-only Phase 1 research fan-out and a stronger/high-effort configuration for Phase 3 implementation worktrees. Respect any provider, model, or budget specified by the user; fall back to single-agent sequential passes when subagents are unavailable.

---

## Phase 0: Surface Map & Ownership Check

Before spawning workers, inspect the top-level repository layout and any ownership or boundary files (for example, `lanes.toml`, workspace manifests, monorepo packages).

1. Partition the codebase into **3–6 strictly disjoint architectural surfaces** (typical split: Concurrency/Core/Storage, Backend/Providers/Network, CLI/TUI, Web/Desktop/MCP/SDK).
2. Assign each surface only the factors from [references/factor-lens-table.md](references/factor-lens-table.md) that credibly apply to it.
3. Identify **shared or generated files** (lockfiles, OpenAPI/schema codegen, generated skills/docs, root manifests) that must stay untouched during parallel worktree edits and be regenerated once after integration.

---

## Phase 1: Parallel Read-Only Research Fan-Out

Launch one read-only research subagent per surface in parallel (`shared` workspace, no edits). Wait reactively for completion rather than polling.

Include in every worker brief:
- Exact directories in scope and directories owned by sibling workers.
- Only the assigned factors, with their systems/UX translations from [references/factor-lens-table.md](references/factor-lens-table.md).
- Hard output contract:
  1. Concrete findings with exact `file:line`, severity/category (`bug`, `safety`, `latency`, `polish`), trigger mechanism, and actionable fix.
  2. Existing strong patterns worth preserving or reusing.
  3. Zero fabricated findings—omit any factor with no genuine evidence in that surface.

---

## Phase 2: Spot-Check & Triage Synthesis

Before reporting to the user:

1. **Spot-check the top 3–5 P0/P1 findings directly on disk** to confirm line numbers, surrounding control flow, and that the defect is real. Drop or downgrade anything unconfirmed.
2. **Present a scannable report:**
   - **P0/P1 Quick Index table** (priority, factor, area, concrete defect + clickable `file:line`) putting real correctness, deadlock, data-loss, and false-zero bugs ahead of UX polish.
   - **Factor-by-factor breakdown** with concrete fixes and file links.
   - **Ready-to-run disjoint worktree slices** if the user wants to proceed to implementation (noting any centralized post-merge codegen steps).
3. Stop and ask whether to fix all findings, fix P0/P1 only, or tackle specific slices—unless the user already authorized implementation.

---

## Phase 3: Isolated-Worktree Execution & Integration (Only When Authorized)

When the user asks to fix findings:

1. **One isolated worktree per disjoint surface slice** (using the harness's native worktree isolation; never create child checkouts manually inside prompts).
2. **Strict file-scope contract per builder:**
   - List exact allowed directories and explicitly exclude sibling scopes plus centralized generated files.
   - Require a regression test for every bug fixed.
   - Require running the slice's fast inner-loop checks/linters (never bypassing git hooks) and committing cleanly on the worktree branch.
   - Ask each builder to report branch name, commit SHAs, tests run, and any cross-slice follow-ups (for example, an integration test struct literal outside its scope or a schema change requiring centralized regeneration).
3. **Centralized integration by the coordinator:**
   - Verify zero file overlaps across branches before integrating.
   - Cherry-pick or merge branches cleanly onto the target branch.
   - Apply any cross-slice integration adjustments and run centralized codegen (schema bless, skill generation, lockfiles) once.
   - Run the repository's unified verification/smoke tier and commit integration fixes through normal hooks. Do not push unless the user explicitly asks.
