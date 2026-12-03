---
name: backend-systems-audit
description: Audit backend servers and distributed services across architecture, data integrity, resilience, tenancy/security, and operability lenses (explicit state machines, dual-write/outbox, fencing tokens, idempotency, authn vs authz, PII/secret redaction, CNSA 2.0 crypto agility, control vs data plane, I/O vs compute bound, query batching, backpressure, static stability, observability, audit logs, schema versioning, feature flags, preemptive pluralization, workflow orchestration, and stack overlays for Effect-TS, Cloudflare/Durable Objects, Rust, and Go) using parallel surface-partitioned subagents, with an optional isolated-worktree fix phase. Use for comprehensive backend server audits; hand off schema rollouts to db-migrations, full vulnerability hunts to security-audit, live outages to incident-triage, and UX/CLI/web feel to systems-feel-audit.
---

# Backend Systems Audit

Audit a backend codebase using concrete systems-engineering lenses that expose real production hazards—dual writes, missing fencing tokens, tenant-isolation gaps, transactions held across network calls, retry storms, control-plane coupling, event-loop starvation, PII leaks, and schema-skew landmines—rather than surface style nitpicks.

Read [references/backend-lens-table.md](references/backend-lens-table.md) before briefing research workers. If Phase 0 detects Effect-TS, Cloudflare Workers/Durable Objects, Rust/Tokio, or Go, also consult [references/stack-overlays.md](references/stack-overlays.md) and include only the matching overlay in the relevant worker briefs.

## Operating defaults

- **Report-only by default:** Complete Phases 0–2 and present a prioritized report and worktree plan. Do not modify source code unless the user explicitly asks to implement fixes.
- **Partition by architectural surface, never by lens:** Splitting workers by lens makes N agents reread the same modules and produce padded "N/A" filler. Split by disjoint backend surfaces so each worker builds deep context and maps 1:1 onto isolated worktrees if fixes are requested.
- **Evidence or cut:** Every finding must cite an exact `file:line`, concrete failure/trigger scenario, production impact, and specific fix. Drop speculative advice ("consider adding caching") and forced analogies.
- **Preserve strong patterns:** Require research passes to record existing primitives (shared context/tenant wrappers, transactional outbox helpers, typed error domains, structured wide-event loggers, retry/bulkhead middleware) so fixes extend local idioms rather than introducing competing abstractions.
- **Respect sibling boundaries:** Hand off zero-downtime migration execution plans to `db-migrations`, adversarial vulnerability hunts to `security-audit`, live production outages to `incident-triage`, and interactive CLI/TUI/Web UX feel to `systems-feel-audit`.
- **Model/effort matching (when the harness supports it):** Use a faster/medium-effort configuration for read-only Phase 1 research fan-out and a stronger/high-effort configuration for Phase 3 implementation worktrees. Honor any provider, model, or budget specified by the user; fall back to single-agent sequential passes when subagents are unavailable.

---

## Phase 0: Surface Map, Plane Split & Stack Detection

Inspect the repository layout, workspace/package manifests, ownership/lane files (for example, `lanes.toml`), database/queue/runtime config, and deployment definitions before launching workers.

1. **Detect stacks:** Note which overlays from [references/stack-overlays.md](references/stack-overlays.md) apply (Effect-TS, Cloudflare Workers / Durable Objects, Rust/Tokio, Go). Ignore overlays for stacks not present.
2. **Partition into 3–6 strictly disjoint surfaces**, typically along:
   - **API / Edge / Auth & Context Layer** (HTTP/RPC/gRPC/GraphQL routers, authn/authz middleware, request context, rate limits, schema decoding)
   - **Domain Core / State & Workflows** (state machines, workflow orchestration, event sourcing/local-first sync, feature flags, composable primitives)
   - **Persistence / Storage & Messaging** (DB queries, batching, transactions, migrations/versioning, outbox/queues, caches)
   - **Workers / Control vs Data Plane / Runtime** (background jobs, I/O vs compute isolation, backpressure, shutdown, chaos/fault handling, external providers)
   - **Observability / Audit / Security & Crypto** (wide events, metrics/traces, audit log, PII/secret redaction, anomaly/circuit-breaker tripwires, key lifecycle/CNSA 2.0)
3. **Identify shared/generated artifacts** (OpenAPI/Protobuf/GraphQL codegen, DB schema snapshots, lockfiles, root registries) that parallel worktrees must leave untouched for a single post-merge regeneration step.

---

## Phase 1: Parallel Read-Only Research Fan-Out

Dispatch one read-only research subagent per surface in parallel (`shared` workspace, no edits). Wait reactively for completion rather than polling.

Include in every worker brief:
- Exact directories in scope and directories owned by sibling workers.
- Only the assigned lenses from [references/backend-lens-table.md](references/backend-lens-table.md) plus any matching stack overlay from [references/stack-overlays.md](references/stack-overlays.md).
- Hard output contract:
  1. Concrete findings with exact `file:line`, severity/category (`data-loss`, `security`, `availability`, `performance`, `evolvability`), concrete trigger scenario, and actionable fix.
  2. Existing strong patterns worth preserving or reusing.
  3. Zero fabricated findings—omit any lens with no genuine evidence in that surface.

---

## Phase 2: Spot-Check & Triage Synthesis

Before reporting to the user:

1. **Spot-check the top 3–5 P0/P1 findings directly on disk** to verify line numbers, callers, transactions, and middleware order. Drop or downgrade anything unconfirmed.
2. **Deliver a scannable report:**
   - **P0/P1 Quick Index table** (priority, lens, surface, concrete defect + clickable `file:line`), putting data corruption, authz/tenant leaks, secret exposure, and outage risks ahead of evolvability polish.
   - **Group-by-group breakdown** (*Data Integrity & State*, *Resilience & Planes*, *Security, Tenancy & Crypto*, *Operability & Evolution*, plus detected stack overlays) with concrete fixes.
   - **Ready-to-run disjoint worktree slices** if the user wants to implement fixes (noting any centralized post-merge codegen/schema steps).
3. Stop and ask whether to fix all findings, fix P0/P1 only, or tackle specific slices—unless the user already authorized implementation.

---

## Phase 3: Isolated-Worktree Execution & Integration (Only When Authorized)

When the user asks to fix findings:

1. **One isolated worktree per disjoint surface slice** (using the harness's native worktree isolation; never create child checkouts manually inside prompts).
2. **Strict file-scope contract per builder:**
   - Name exact allowed directories and explicitly exclude sibling scopes plus centralized generated files.
   - Require a behavioral regression test for every bug fixed (using injectable clocks/faults rather than flaky sleeps).
   - Require running the slice's fast checks/linters without bypassing git hooks, and committing cleanly on the worktree branch.
   - Report branch name, commit SHAs, tests run, and any cross-slice follow-ups (struct literal updates, centralized schema/codegen refresh).
3. **Centralized integration by the coordinator:**
   - Verify zero file overlaps across branches before integrating.
   - Cherry-pick or merge cleanly onto the target branch.
   - Apply cross-slice adjustments and run centralized codegen/schema bless once.
   - Run the repository's unified verification suite through normal hooks. Do not push unless explicitly requested.
