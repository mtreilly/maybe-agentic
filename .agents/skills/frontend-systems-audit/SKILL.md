---
name: frontend-systems-audit
description: Audit frontend applications across engineering architecture, state/async correctness, browser runtime, client security, and resilience lenses (race conditions and AbortController, URL-as-state, server vs client state, derived vs effect state, explicit UI state machines, optimistic rollback and form durability, render/network waterfalls, bundle splitting, INP/main-thread work, hydration/CLS, memory and listener leaks, realtime/offline resilience, XSS/sinks, token/storage hygiene, postMessage/origin/CSP, focus/portal architecture, error boundaries, i18n/RTL, design-system tokens, client observability, plus optional React/Next.js/TanStack, Tailwind/CSS, Vanilla/HTMX, and Electron/Tauri/WebView overlays) using parallel surface-partitioned subagents, with an optional isolated-worktree fix phase. Use for codebase-wide frontend engineering audits; hand off visual/copy/layout craft to design-review and better-*, animation profiling to ui-performance, interactive QA breakage to break-ui, and cross-stack feel/backend concurrency to systems-feel-audit.
---

# Frontend Systems Audit

Audit a frontend codebase for the systems-engineering failures that break real web and desktop-webview applications—out-of-order async races, `useEffect` sync chains, network waterfalls, bundle bloat, hydration mismatches, memory/subscription leaks, XSS/storage/origin gaps, broken focus traps, and error-boundary holes—rather than subjective visual taste.

Read [references/frontend-lens-table.md](references/frontend-lens-table.md) before briefing research workers. If Phase 0 detects React/Next.js/TanStack, Tailwind/CSS, Vanilla/HTMX server fragments, or Electron/Tauri/WebViews, also consult [references/stack-overlays.md](references/stack-overlays.md) and include only the matching overlay in the relevant worker briefs.

## Operating defaults

- **Report-only by default:** Complete Phases 0–2 and stop with a prioritized report and worktree plan. Do not edit source code unless the user explicitly asks to implement fixes.
- **Partition by architectural surface, never by lens:** Splitting workers by lens causes N agents to reread the same components and produce padded "N/A" filler. Split by disjoint frontend surfaces so each worker builds deep context and maps 1:1 onto isolated worktrees if implementation is requested.
- **Evidence or cut:** Every finding must cite an exact `file:line`, concrete trigger or reproduction scenario, user/runtime impact, and specific fix. Drop speculative advice ("consider memoizing") and forced analogies.
- **Preserve strong local patterns:** Require research passes to record existing primitives (shared query hooks, design-system tokens, URL-param hooks, modal/focus-trap components, error boundaries, sanitization helpers) so fixes extend local idioms instead of inventing competing abstractions.
- **Respect sibling boundaries:** Hand off visual design, typography, colors, layout craft, copy, and single-screen UX critiques to `design-review` and `better-*`, frame-level rendering/animation profiling to `ui-performance`, interactive browser stress-testing to `break-ui`, and cross-stack feel/backend concurrency to `systems-feel-audit`.
- **Model/effort matching (when the harness supports it):** Use a faster/medium-effort configuration for read-only Phase 1 research fan-out and a stronger/high-effort configuration for Phase 3 implementation worktrees. Respect any provider, model, or budget specified by the user; fall back to single-agent sequential passes when subagents are unavailable.

---

## Phase 0: Surface Map & Stack Detection

Inspect the repository layout, `package.json`, bundler/router/framework config, workspace/monorepo packages, and any ownership/lane files before launching workers.

1. **Detect stacks:** Note which overlays from [references/stack-overlays.md](references/stack-overlays.md) apply (React/Next.js/TanStack, Tailwind/CSS, Vanilla/HTMX, Electron/Tauri/WebView). Ignore overlays for stacks not present.
2. **Partition into 3–6 strictly disjoint surfaces**, typically along:
   - **Routing, Shell & Data Layer** (router, URL/search params, API/query client, server-state caches, realtime SSE/WebSocket clients, auth/session storage)
   - **Core Feature Flows & Forms** (primary interactive workflows, mutations/optimistic updates, form state/validation, explicit UI state machines)
   - **Shared UI Kit / Design System & A11y** (modals/drawers/portals, focus management, keyboard navigation, semantic tokens, i18n/RTL, error boundaries)
   - **Build, SSR / Hydration & Browser Runtime** (bundler/code-splitting config, SSR/RSC boundaries, fonts/media/CLS, service workers/offline, telemetry/RUM, CSP/security headers)
   - **Desktop / WebView Shell** *(when Electron/Tauri/Capacitor is present)* (preload/IPC bridge, protocol handlers, window lifecycle)
3. **Identify shared/generated artifacts** (generated API/GraphQL types, route trees, lockfiles, icon sprites, design-token outputs) that parallel worktrees must leave untouched for a single post-merge regeneration step.

---

## Phase 1: Parallel Read-Only Research Fan-Out

Dispatch one read-only research subagent per surface in parallel (`shared` workspace, no edits). Wait reactively for completion rather than polling.

Include in every worker brief:
- Exact directories in scope and directories owned by sibling workers.
- Only the assigned lenses from [references/frontend-lens-table.md](references/frontend-lens-table.md) plus any matching stack overlay from [references/stack-overlays.md](references/stack-overlays.md).
- Hard output contract:
  1. Concrete findings with exact `file:line`, severity/category (`correctness`, `security`, `performance`, `accessibility`, `maintainability`), concrete trigger scenario, and actionable fix.
  2. Existing strong patterns worth preserving or reusing.
  3. Zero fabricated findings—omit any lens with no genuine evidence in that surface.

---

## Phase 2: Spot-Check & Triage Synthesis

Before reporting to the user:

1. **Spot-check the top 3–5 P0/P1 findings directly on disk** to verify line numbers, effect dependencies, sinks, and callers. Drop or downgrade anything unconfirmed.
2. **Deliver a scannable report:**
   - **P0/P1 Quick Index table** (priority, lens, surface, concrete defect + clickable `file:line`), putting XSS/token exposure, data-loss races, memory/crash bugs, and broken keyboard/focus traps ahead of polish.
   - **Group-by-group breakdown** (*State & Async*, *Runtime & Loading*, *Client Security*, *A11y/I18n/Resilience/Design System*, plus detected stack overlays) with concrete fixes.
   - **Ready-to-run disjoint worktree slices** if the user wants to implement fixes (noting any centralized post-merge codegen/typegen steps).
3. Stop and ask whether to fix all findings, fix P0/P1 only, or tackle specific slices—unless the user already authorized implementation.

---

## Phase 3: Isolated-Worktree Execution & Integration (Only When Authorized)

When the user asks to fix findings:

1. **One isolated worktree per disjoint surface slice** (using the harness's native worktree isolation; never create child checkouts manually inside prompts).
2. **Strict file-scope contract per builder:**
   - Name exact allowed directories and explicitly exclude sibling scopes plus centralized generated files.
   - Require a behavioral regression test for every bug fixed (testing observable state/DOM/abort/rollback behavior rather than private internals).
   - Require running the slice's typecheck/lint/unit tests without bypassing git hooks, and committing cleanly on the worktree branch.
   - Report branch name, commit SHAs, tests run, and any cross-slice follow-ups.
3. **Centralized integration by the coordinator:**
   - Verify zero file overlaps across branches before integrating.
   - Cherry-pick or merge cleanly onto the target branch.
   - Run centralized codegen/route-gen/typecheck once and run the repository's unified verification suite through normal hooks. Do not push unless explicitly requested.
