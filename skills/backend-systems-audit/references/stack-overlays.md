# Optional Stack Overlays

Load and assign an overlay **only** when Phase 0 confirms that stack is present in the target repository.

## Effect-TS Overlay

Hunt for these Effect-TS-specific defects:
- **Error channel erosion:** Swallowing typed errors into `Effect.die`, `Effect.orDie`, or `unknown` at internal boundaries instead of modeling recoverable domain errors (`Data.TaggedError`) and reserving defects for true bugs.
- **`Layer` & `Scope` lifecycle leaks:** Creating live resources (DB pools, HTTP clients, sockets, background fibers) outside `Effect.acquireRelease` / `Layer.scoped`, or rebuilding stateful layers per request instead of memoizing/sharing them.
- **Fiber interruption & supervision hazards:** Using `Effect.forkDaemon` without ownership/shutdown hooks, ignoring interruption boundaries inside `Effect.async` (missing cleanup finalizer), or leaking unawaited background fibers on request cancellation.
- **Unbounded concurrency:** `Effect.all(..., { concurrency: "unbounded" })` or `Effect.forEach` without a bounded concurrency cap over user-controlled arrays, causing DB pool exhaustion or upstream rate-limit trips.
- **Boundary decoding:** Skipping `Schema.decodeUnknown` on external HTTP/webhook/queue/env inputs or failing to version persisted `Schema` encodings.
- **Ambient clock/randomness:** Calling `Date.now()` or `Math.random()` directly inside effects instead of `Clock` / `Random` services, breaking `TestClock` determinism.

## Cloudflare Workers & Durable Objects Overlay

Hunt for these Cloudflare-specific defects:
- **Durable Object single-threaded & storage hazards:**
  - Relying on in-memory JS fields across hibernation or eviction instead of persisting authoritative state in `state.storage` / SQLite storage.
  - Using `async`/`await` I/O (like `fetch`) inside state mutations without `blockConcurrencyWhile` or input/output gate awareness, introducing interleaving races.
  - Non-idempotent `alarm()` handlers (alarms are at-least-once and can re-run after crashes/retries), or overwriting an earlier scheduled alarm with a later `setAlarm()`.
  - Unbounded single-DO hotspotting (routing all tenants or a global counter to one named Durable Object instead of sharding / preemptive pluralization).
- **Worker isolate & binding limits:**
  - Exceeding subrequest caps (fan-out loops without batching), CPU time ceilings on compute-bound parsing/crypto, or isolate memory caps (buffering large R2/fetch bodies in RAM instead of streaming `ReadableStream`).
  - Missing `ctx.waitUntil(...)` on background telemetry/audit flushes—or misusing `waitUntil` for critical writes that must survive isolate eviction (use Queues or Durable Objects instead).
  - Treating eventually consistent KV reads as strongly consistent locks/rate-limits/revocations.
  - Missing `AbortSignal.timeout(...)` on outbound `fetch()` calls, or missing idempotency/DLQ handling on Cloudflare Queues consumers.

## Rust / Tokio Overlay

Hunt for these Rust/Tokio-specific defects:
- **Executor starvation:** Calling blocking filesystem/DNS/SQLite/sync-mutex/CPU-heavy work on Tokio worker threads instead of `spawn_blocking` or dedicated pools; holding `std::sync::Mutex` across `.await`.
- **Cancellation safety:** Using non-cancel-safe futures inside `tokio::select!` loops (dropping partial reads/writes or losing messages), or missing `Drop` guards for leases/in-flight counters when tasks abort.
- **Lost wakeups & channel deadlocks:** `tokio::sync::Notify::notified()` without pinning + `.enable()` before dropping state locks; bounded channel send/recv cycles; unowned `tokio::spawn` tasks leaking on shutdown.
- **Panic & unwind safety:** `unwrap()`/`expect()` in library/server request paths, lock poisoning silently panicking other requests, or integer/allocation DoS on untrusted length prefixes.

## Go Server Overlay

Hunt for these Go-specific defects:
- **Context & cancellation gaps:** Dropping incoming `r.Context()` in favor of `context.Background()` on downstream DB/HTTP calls, or ignoring `ctx.Err()` inside retry/poll loops.
- **Goroutine & resource leaks:** Unbuffered channel sends in goroutines with no `ctx.Done()` select branch, unclosed `resp.Body` (or not draining before close, breaking HTTP keep-alive reuse), unclosed `sql.Rows`, or `time.After` inside hot loops.
- **Unbounded fan-out & shared mutation:** Spawning `go func()` per item in a slice without `errgroup.SetLimit(N)` / semaphore, or data races on shared maps/caches/clients.
- **Server & HTTP client defaults:** Using `http.DefaultClient` (zero timeout!), missing `ReadHeaderTimeout` / `IdleTimeout` on `http.Server`, or missing `singleflight.Group` on hot cache fills.
