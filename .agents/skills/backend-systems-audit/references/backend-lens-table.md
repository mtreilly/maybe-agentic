# Backend Systems Lens Table

Translate each architectural keyword into concrete code-level defect signatures so research subagents hunt real server failures rather than writing generic checklists.

## 1. Data Integrity, State & Modeling

| Lens | Concrete Defect Signatures to Hunt |
| --- | --- |
| **Explicit state machine** | Boolean flag soup (`isPending && !isCancelled && settledAt != null`), invalid state transitions accepted silently, terminal states overwritten by late retries, missing exhaustive match on status enums. |
| **Dual-write hazard / transactional outbox** | Writing to the DB and then publishing to a queue, webhook, search index, or cache outside a transactional outbox—leaving ghost events on rollback or dropped events on crash. |
| **Fencing tokens & split-brain** | Distributed locks, leases, or leader/worker ownership without monotonic epochs/generations checked on write, allowing a paused or GC-stalled worker to clobber a newer owner. |
| **TOCTOU & optimistic concurrency (CAS)** | Read-check-then-write flows missing conditional writes (`WHERE version = ?`, `ON CONFLICT`, `SELECT FOR UPDATE`, ETag/If-Match), allowing concurrent lost updates or double spends. |
| **Idempotency keys & deduplication** | Mutating endpoints, webhooks, or queue handlers without caller/event idempotency keys (or accepting a reused key with mismatched payload instead of refusing), causing duplicate side effects on retry. |
| **Workflow orchestration** | Multi-step distributed flows run in fragile in-memory handlers with no durable step checkpointing, missing compensation/rollback on partial failure, or non-deterministic step replay. |
| **Event-sourced & local-first** | Mutating derived projections directly instead of deriving from the log, non-idempotent replay/projections, missing causal/conflict resolution rules or tombstones for offline/local-first sync. |
| **Parse, don't validate** | Raw strings, untyped maps, or nullable wire objects passed deep into domain logic and re-validated ad hoc instead of decoded once into narrow domain types at the boundary. |
| **Composable primitives** | Monolithic service classes conflating transport, auth, persistence, and domain logic instead of small orthogonal primitives with explicit typed errors and a pure core. |
| **Preemptive pluralization** | Hardcoded singletons (`orgId`, `apiKey`, `primaryRegion`, `provider`, `activeWorkspace`) baked into schemas/APIs where 1→N is inevitable (multi-tenant, key rotation, multi-provider, multi-region). |
| **Clock & time hazards** | Wall clock (`Date.now()` / `SystemTime::now()`) used for elapsed durations/TTLs instead of monotonic time, implicit host timezone assumptions, un-injectable clocks preventing deterministic tests, zero tolerance for cross-node clock skew. |

## 2. Resilience, Load & Execution Planes

| Lens | Concrete Defect Signatures to Hunt |
| --- | --- |
| **Control plane vs data plane** | Hot data-plane requests synchronously depending on control-plane DBs, admin APIs, billing lookups, or config reloads—turning a control-plane hiccup into a full data-plane outage. |
| **Static stability** | Systems that cannot continue serving from last-known-good cached state (routes, JWKS, flags, entitlements, policies) when an upstream control plane or IdP is unreachable. |
| **I/O bound vs compute bound** | CPU-heavy work (crypto, compression, PDF/image processing, regex/JSON parsing of huge payloads, synchronous fs/hashing) running on the async/event-loop thread pool and starving I/O latency. |
| **Batching DB queries & transaction hygiene** | N+1 query loops inside request handlers or resolvers, missing `IN`/DataLoader batching or keyset pagination, unbounded `SELECT *`, or holding DB transactions/connections open across external HTTP/RPC/LLM calls. |
| **Backpressure, bulkheads & load shedding** | Unbounded in-memory queues/channels, shared worker/DB pools with no per-tenant isolation, missing `429`/`503` + `Retry-After` shedding when saturated. |
| **Retry storms & jittered backoff** | Fixed-interval retries without full jitter, unbounded retry counts, retrying non-retryable `4xx` errors, or multiplicative retry amplification across stacked service tiers. |
| **Deadline propagation & cancellation** | Missing request deadlines or unpropagated `context`/AbortSignal into downstream RPCs and SQL `statement_timeout`, so timed-out/cancelled callers keep burning CPU and DB connections. |
| **Singleflight / thundering herd** | Concurrent cache misses, token refreshes, or expensive aggregations all hitting the DB/origin simultaneously instead of coalescing behind a singleflight/request-dedup barrier. |
| **Poison-pill & dead-letter isolation** | A single malformed queue message or corrupt record crash-looping a worker or blocking a partition indefinitely with no max-attempts cap or dead-letter routing. |
| **Chaos engineering & fault boundaries** | Missing fault-injection seams or untested crash/timeout windows (lost answer after commit, partial write, slow DNS, clock jump, disk full, upstream 502). |
| **Graceful shutdown & drain** | `SIGTERM` killing in-flight requests mid-transaction, dropping buffered telemetry/audit events, or leaving sockets/locks uncleaned. |

## 3. Security, Tenancy & Cryptography

| Lens | Concrete Defect Signatures to Hunt |
| --- | --- |
| **Authn vs authz** | Treating authentication (valid JWT/session) as authorization, missing object/action-level permission checks, fail-open default allow policies, or inconsistent authz across REST/GraphQL/WebSocket/worker paths. |
| **Tenant isolation / BOLA (IDOR)** | Queries, cache keys, object-storage prefixes, or queue jobs keyed only by resource ID without structurally binding tenant/org scope from the verified context layer. |
| **Confused deputy & capability attenuation** | Internal RPCs or background jobs executing with ambient admin credentials instead of propagating attenuated caller scope/delegation ceilings. |
| **PII & secret redaction** | Tokens, passwords, cookies, Authorization headers, signed URLs, emails, or request bodies logged in error paths, panic/stack dumps, debug formatting, traces, or metrics without boundary redaction. |
| **SSRF, egress & path confinement** | Unvalidated user-supplied URLs fetched server-side (missing private-IP/metadata/DNS-rebinding checks), or archive/file paths lacking normalized root confinement (`..`/symlink escape). |
| **NSA CNSA Suite 2.0 & crypto agility** | Hardcoded legacy algorithms (SHA-1/MD5/RSA-2048/CBC) or unversioned ciphertexts/signatures with no algorithm negotiation, missing `kid` (key ID) for zero-downtime key rotation, non-constant-time secret comparisons, or barriers to post-quantum (ML-KEM / ML-DSA / AES-256 / SHA-384+) migration. |

## 4. Operability, Evolution & Control

| Lens | Concrete Defect Signatures to Hunt |
| --- | --- |
| **Context layer** | Ad-hoc parameter drilling or ambient globals instead of a typed request context carrying actor, tenant, trace/correlation ID, deadline, idempotency key, and feature-flag snapshot across boundaries. |
| **Observability & wide events** | Scattered unstructured `console.log`/`println!` spam lacking request/trace correlation, missing canonical wide events (actor, tenant, timings, DB count, outcome, error code), or unbounded high-cardinality metric labels causing telemetry blowups. |
| **Audit log** | Security- or billing-relevant mutations lacking an append-only, actor/tenant/target/before-after/reason-attributed audit trail (or audit writes that silently fail without alerting/failing closed where required). |
| **Anomaly detection** | No tripwires, circuit breakers, spend/quota ceilings, error-budget alarms, or drift checks for runaway retries, sudden 5xx spikes, or abnormal tenant usage. |
| **Versioning schemas & mixed-version skew** | Breaking wire, event, cache, or DB schema changes without expand-contract compatibility, strict unknown-field rejection breaking N/N+1 rolling deploys, or unversioned persisted blobs/events. |
| **Feature flags** | Missing kill switches for risky paths, flags evaluated inconsistently across one request (not snapshotted in context), stale permanent flags accumulating dead branches, or flags bypassing authz/billing invariants. |
| **Resource & pool leaks** | Unclosed HTTP response bodies, DB rows/cursors, file descriptors, timers, or unbounded in-memory `Map`/`HashMap` caches growing forever under uptime. |

## Surface-to-Lens Assignment Guide

Assign only the lenses that credibly apply to each worker's surface in Phase 1:

- **API / Edge / Auth & Context:** Authn vs authz, tenant isolation/BOLA, context layer, parse-don't-validate, idempotency keys, deadline propagation, PII/secret redaction, SSRF/egress, schema versioning, wide events.
- **Domain Core / State & Workflows:** Explicit state machines, composable primitives, workflow orchestration, dual-write/outbox, TOCTOU/CAS, event-sourced/local-first, preemptive pluralization, feature flags, clock hazards.
- **Persistence / Storage & Messaging:** Batching DB queries & transaction hygiene, transactional outbox, fencing tokens, schema versioning/skew, singleflight, poison-pill/DLQ, resource/pool leaks, tenant-scoped keys.
- **Workers / Runtime / Planes:** Control plane vs data plane, static stability, I/O vs compute bound, backpressure/bulkheads/load shedding, retry storms & jittered backoff, chaos/fault boundaries, graceful shutdown & drain.
- **Observability / Audit / Security & Crypto:** Audit log, observability & wide events, PII/secret redaction, anomaly detection, NSA CNSA Suite 2.0 / crypto agility, confused deputy & capability attenuation.
