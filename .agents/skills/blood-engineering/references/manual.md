# Blood Engineering Field Manual

Version-agnostic empirical reference distilled from porting and optimising ~122k LOC of Blood (`hand-puppets-blood`, 46 commits, 21 packages) alongside production Blood repos (`hydraulics`, `cradle`, `somewhere-net-blood`). Measurements below reflect the `hand-puppets-blood` baseline captured during the `0.0.25` release era; treat exact timings as order-of-magnitude guidance and re-measure on your active toolchain with `blood --self-profile` and `blood bench`.

---

## 1. Toolchain Setup, Fork Isolation & Platform Gotchas

### Required Tools
- **Blood** (stock release via `~/.blood/bin/blood`, pinned `~/.blood/toolchains/v<ver>/blood`, or a local fork binary), keeping `blood` and its precompiled `std-store/` together. Note: `blood daemon` and `BLOOD_DAEMON` were removed in `v0.0.27` in favour of fast one-shot persistent-store runs.
- **Active toolchain docs (always match your binary):**
  - Built-in drift-tested skill: `~/.blood/toolchains/v<ver>/share/skill/SKILL.md` (where `<ver>` matches `blood --version`; for a fork build, use its adjacent `share/skill/SKILL.md`).
  - Offline guides & help: `blood guide`, `blood guide std`, `blood guide upgrading`, and `blood --help-all`.
  - Do not assume `~/.blood/default` matches a workspace pin or local fork.
- **Clang 16+** (`$BLOOD_CC`, e.g. `clang` or `clang-21`).
- **`wasm-ld`** (`$BLOOD_WASM_LD`) for `--target wasm32-unknown-unknown` (from `lld` or rustup's `gcc-ld/wasm-ld`).
- **Binaryen `wasm-opt`** for release WASM size/speed passes.

### Upgrading, Packages & Offline Flags
- **Upgrading across releases:** Run `blood rewrite --to <ver>` (preview by default; pass `--from <ver>` on unpinned workspaces and `--apply` to write) and consult `blood guide upgrading`.
- **First-party package catalogue:** Run `blood pkg search [QUERY]` offline before writing helpers. Notable early FFI-backed crypto/TLS options include `crypto.awslc` and `tls.awslc` (`blood pkg search awslc`).
- **Offline mode:** Pass `--offline` (on `check`, `test`, `build`, `run`, `pkg`, and `update`) or set `BLOOD_OFFLINE` to avoid network traffic in reproducible/air-gapped loops.

### Fork & Multi-Compiler Isolation
When running a local fork (or a pinned release binary) alongside stock `blood`, never share a store or cache directory:
1. Unset any ambient `BLOOD_DB` (`unset BLOOD_DB`) before exporting your dedicated path.
2. Set `BLOOD_TOOLCHAIN=local` so the compiler executes itself instead of dispatching to another installed toolchain.
3. Isolate `BLOOD_CACHE_DIR` per compiler binary identity (for example, keyed by a short `sha256sum` prefix of `readlink -f "$BLOOD_BIN"`) so fork and stock artifacts never collide in `~/.cache/blood`.
4. Ensure both `BLOOD_DB` and `BLOOD_CACHE_DIR` are outside the Git checkout and `chmod 0700`.

### Platform Quirks
- **Linux `ld.bfd` TLS mismatch (`--dev` native link):** Without `ld.lld`, default `--dev` native linking can fail against GNU `/usr/bin/ld.bfd` on `__blood_heap_allocs` / `__blood_arena_base` TLS sections. Install `lld` or build/test native targets with `--release`.
- **macOS `SUN_LEN` 103-byte cap:** Always set `TMPDIR=/tmp` when tests create Unix domain sockets on macOS.
- **Non-interactive SSH on macOS:** Login `PATH` is skipped; prepend `export PATH=/opt/homebrew/bin:$HOME/.local/bin:$HOME/.blood/bin:$HOME/.blood/default/bin:$PATH`.
- **`BLOOD_DB` directory constraints:**
  - Blood refuses any `BLOOD_DB` located **inside the Git checkout** (`cache directory ... is inside checkout`). Place explicit DBs under `${XDG_CACHE_HOME:-$HOME/.cache}/<project>/...` or `/tmp/...`.
  - Blood refuses group- or world-writable DB directories (`0775` under umask `0002`). Always create with `mkdir -p -m 0700 "$DB" && chmod 0700 "$DB"`.
  - Prune periodically with `blood cache prune --max-gb 4` (stores easily grow to `5–10 GB` across builds).

---

## 2. Language, Ownership & Parity Traps

### 2.1 Syntax Source of Truth
Do **not** maintain a duplicate syntax table here — Blood evolves rapidly before 1.0, and the active toolchain ships its own drift-tested table. Always consult:
- `~/.blood/toolchains/v<ver>/share/skill/SKILL.md` (for `<ver>` reported by `blood --version`)
- `blood guide` (core laws, workflow, idioms)
- `blood guide std` (exact `std` signatures)
- `blood guide upgrading` + `blood rewrite --to <ver>` (migration passes)
- `blood --help-all` (all verbs and flags)
- `blood pkg search [QUERY]` (offline first-party packages, including `crypto.awslc` and `tls.awslc`)

### 2.2 Ownership, Memory & Capabilities
- **Zero-RC 24-byte buffers:** `Vec<T>` and `str` (`<= 23 B` inline SSO) have unique ownership and zero hidden refcounts or CoW. Use `std.mem.take` / `std.mem.replace` to move fields out of a `mut` struct without cloning.
- **Avoid `@derive(Copy)` on structs `> 64 B`:** `blood lint` flags `large_copy_struct`; copying large structs (e.g. 276 B physics bodies) by value inside hot loops ruins x86-64 codegen. Mutate in place (`w.puppets[i].x = ...`).
- **Flat arenas over pointer graphs:** Prefer `Vec<T>` indexed by `u64`/`i64` for cache locality, determinism, and trivial cloning/serialisation.
- **Threads & sharing:** Use `Shared<T>` (linear — call `x.share()` inside `fork { ... }`), `Channel<T>`/`Sink<T>`, and pad cross-thread atomics with `@align(128)` or `std.sync.CachePadded<T>`.
- **HashDoS note:** `Map`, `Set`, and `OrderedMap` are unseeded; use `std.SecureMap` for untrusted keys.
- **Keep cores `caps: []`:** Push filesystem, clock, network, and C FFI behind narrow `service` / `extern service` seams at workspace edges so core logic tests cleanly under `std.sys.MemFs`, `std.sys.Clock.Test`, and `std.sim.NetEnv`.

### 2.3 Arithmetic, Overflow & Safety Traps
- **Checked arithmetic traps on overflow:** Wrap intentional wrapping math (PRNG, LCG, FNV-1a, CRC, rollover sequence numbers) in `@overflow(wrap)`.
- **Overflow-safe bounds checks:** Write `offset > buf.len() || buf.len() - offset < size`, never `offset + size > buf.len()` (traps at `std.u64.MAX`).
- **Sequence number rollover:** Use rollover-aware wrapping subtraction, never `seq <= threshold` (permanently rejects every frame after `0x7fffffff -> 1`).
- **`f32` decrement loops hang at `>= 2^24`:** Snapshot inputs with `flow = 2^26` make `flow -= 1.0` a no-op in IEEE-754 `f32`, hanging `while (flow >= 1.0)` forever. Validate finite domain bounds on deserialisation *and* cap loop iterations.
- **Large finite trig arguments:** Naive `P1/P2` range reduction explodes on `cos(2e19)` (`-3e33`) and saturates `i64`. Delegate `|x| > 1e6` to `std.f64.cos`/`std.f64.sin`.
- **Empty `.blood` files fail direct file globs:** `blood check pkg/foo/*.blood` fails on empty `lib.blood` with `no matching definitions`. Check the workspace or pass package directories (`pkg/foo`).
- **All-or-nothing workspace load:** One syntax error in any member blocks `blood check` for every other member. Keep every file parse-clean.

### 2.4 Cross-Language Parity Traps (TS/JS & Rust -> Blood)
- **JS `Math.round` ties toward `+Infinity`:** `std.f64.round(-1.5) == -2`, JS gives `-1`, and `floor(x + 0.5)` fails at `0.49999999999999994`. Exact JS `Math.round`:
  ```blood
  let f = std.f64.floor(x)
  if (x - f >= 0.5) { f + 1.0 } else { f }
  ```
- **JS `Float32Array` storage:** Store grids and filter histories as `f32`, compute intermediates in `f64`, and round back on write.
- **UTF-8 vs UTF-16 lengths/digests:** `str.len()` counts UTF-8 bytes; multi-byte characters (such as `·`) differ from JS UTF-16 `.length`.
- **3-state `Option<bool>`:** Never collapse JS `boolean | undefined` into `bool`.
- **Never copy `Rng` into child structs:** That forks the stream and duplicates random draws. Pass `mut rng` explicitly.
- **Canonical ordering:** Sort deduplicated entity/seat IDs ascending before stepping, emitting events, or digesting.
- **3D math parity:** Three.js `Color` lerps in linear space (converting sRGB hex at boundaries); use ear-clipping (not fan triangulation) on concave polygons; use `Mat4.invert_affine` and inverse-transpose 3×3 for normals under non-uniform scale; honour dynamic `draw_count`.

### 2.5 WASM & FFI Patterns
- **Every `@export("sym")` must be listed in `package.blood`'s `ffi: Ffi { symbols: [...] }`** or tests/builds are `refused`.
- **Package-level export granularity:** Blood exports every `@export` in a package together. Stage standalone micro-bundles into tiny entry packages exporting only their own ABI.
- **Zero-copy persistent handles via `std.hot.box_*`:** Store a `u64` box pointer in a small C slot table, zero the slot *before* `box_take`/`box_into_inner` so a trap cannot double-free, and expose raw linear-memory pointers (`*_ptr`, `*_len`). Total overhead of `std.hot.box_*` is only `+2.7 KB` gzip.
- **Preserve handle-level state across resets:** Carry handle-scoped fields (`room_online`, `room_size`, `dpr`, `tracker`) across `select_scene` session recreation.

---

## 3. Build Speed, Caching & Dev-Loop Engineering

Measured with `blood --self-profile` and `BLOOD_TEST_PROFILE=1` on a 122k-LOC workspace (`hand-puppets-blood`):

| Operation | Slow Pattern | Fast Pattern | Root Cause |
|---|---|---|---|
| `blood check` | `2.58s` (cold DB) | `0.04s` (1-line warm persistent DB) | Cold DB rebuilds store (`64×` slower); `blood daemon` removed in `v0.0.27` |
| `blood test` (1 pkg) | `5.69s` (`.blood` file arg) | `1.05s` (`pkg/<name>`) / `0.18s` warm | File args trigger `5×` reachability scan |
| `blood test --engine vm` | `66.26s` + 4 fuel traps | `0.18s–1.05s` (`native`) | Physics/game loops hit VM fuel trap 7 |
| Workspace `blood test` (repeat) | `5.19s–24.07s` (36 uncached) | `0.05s` (`--skip-tag fuzz,uncached`, 318/318 cached) | Uncached FFI/clock/fork tests force cohort link |
| `wasm_entry` (1-line edit) | `10.11s` (`--opt z --lto full`) | `1.28s` (`--dev`) / `1.34s` (`--opt z --lto thin`) | `9.30s` (`92.3%`) in single-threaded `wasm-ld` LTO |
| `wasm_entry` `--opt 3 --lto full` | `16.19s` | Release/bench only | `13.09s` (`80.9%`) in `wasm-ld` LTO |
| 5 WASM targets (`--fast --all`) | `~45s+` serial + `mktemp` DB | `7.60s` cold / `0.50s` repeat | Parallel jobs + persistent `0700` per-target DBs |
| Full inner loop (`make dev`) | `~60–80s` | `3.50s` | Tiered changed-pkg tests + thin LTO + `--app-only` smoke |

### Why Verdict Caching Misses
Blood caches pure test verdicts automatically unless a test uses:
1. Any `extern service` (C FFI)
2. `std.perf.now_ns()` or wall-clock I/O
3. `fork { ... }` live threads
4. Seeded fuzzing `(seed: u64)`

Even one uncached test in `pkg/core` re-emits and links the entire `core` cohort on every workspace test run. Tag fuzz tests with `@tag("fuzz")` and FFI/clock/thread tests with `@tag("uncached")`, skip them in inner-loop tiers (`--skip-tag fuzz,uncached`), and run all tests in `pre-push` and CI.

### Build & Watcher Hardening
- Set `SHELL := /usr/bin/env bash` and `.SHELLFLAGS := -euo pipefail -c` in `Makefile` so compound recipes fail immediately on any non-zero exit.
- Validate explicit `BASE=<ref>` via `git rev-parse --verify` and fail loudly instead of silently returning 0 changed packages.
- Never put wildcard `rm -rf /tmp/blood-db-*` in `cache-prune`; prune only via `blood cache prune --max-gb 4` and opt-in project-local cache dirs.
- When build scripts run a local fork or pinned binary, unset ambient `BLOOD_DB`, set `BLOOD_TOOLCHAIN=local`, and key `BLOOD_CACHE_DIR` by compiler binary identity.
- In file watchers (`dev-watch.sh`), compare a file fingerprint before and after each rebuild so saves arriving mid-build trigger a coalesced follow-up rebuild instead of being lost by one-shot `inotifywait`.

---

## 4. Performance Playbook (Measured Results)

Across 25 parity workloads vs TypeScript + Rust WASM (5 interleaved rounds on an idle 8-core AMD EPYC host):
- **Blood Native `--release`:** `6.06×` geomean (`25/25` wins)
- **Blood Native `--opt 3 --lto full + PGO`:** `7.01×` geomean (`25/25` wins; `1.16×` over `--release`, `1.32×` on bonus workloads)
- **Blood WASM `-Oz` + `wasm-opt -Oz --converge`:** `2.07×` geomean (`24/25` wins)
- **Blood WASM `-O4` + `wasm-opt -O4 --converge`:** `2.35×` geomean (`25/25` wins; `1.86×` vs original Rust WASM across standalone crates)

### Highest-Leverage Code Wins
1. **Direct binary encoding into reused `std.bytes.Bytes`:** `17.6×` native speedup on `whirlpool` (`50×–70×` vs TS) by eliminating intermediate command `Vec`/enum allocations.
2. **SoA layout + `std.simd` (AVX2 / SIMD128):** `6.0×–7.2×` on `world3d.magic` and `~3×` in `fields.blood` using flat parallel `f32`/`f64` arrays.
3. **Zero-copy `std.hot.box_*` WASM linear-memory ABI:** `2.6×–3.9×` on `audio_dsp` foley/voice with zero host imports.
4. **Eliminate `large_copy_struct`, `while_push_grow`, and `needless_clone`:** `2.2×` on `sim_core` (`2.79×` vs Rust WASM) and `1.25×–1.52×` on `Ragdoll`. Borrow via `v[i]`/`get_view(i)`, reuse `.clear()` buffers, and take `let b: [u8] = s` once instead of repeated `s.byte(i)`.
5. **Lock steady-state hot paths with `@budget(max_heap_allocs: 0, max_buffer_copies: 0)`** on private test wrappers so future clones trap immediately.

### Compiler Flags, PGO & WASM Size
- **Native:** `--lto thin` gives `+10.5%` quickly; `--opt 3 --lto full` + 2-stage LLVM PGO (`--pgo generate=DIR` -> `llvm-profdata merge` -> `--pgo use=merged.profdata`) gives **`+21%–28%`** over `--release` *and* a smaller binary (`3.47 MB` vs `3.86 MB`). Avoid blindly defaulting to `BLOOD_CPU=native` / `x86-64-v4` (regressed `world3d.magic` on AMD EPYC AVX-512).
- **WASM flags:** `--lto thin` is a fast dev mode (`1.34s` incremental), though it was a size no-op on `wasm32` in the measured `0.0.25` baseline (re-verify on newer releases). Use `--lto full` + Binaryen `wasm-opt` for release cuts (`-9%` to `-25%` raw size, `+14%–23%` speed at `-O4`). Mandatory `wasm-opt` feature flags for Blood WASM output:
  ```text
  --enable-simd --enable-bulk-memory --enable-nontrapping-float-to-int --enable-sign-ext --enable-mutable-globals
  ```
- **WASM size attribution:** `95.6%` is Code, `4.1%` Data, and the entire Blood runtime + C slot table + `std.hot.box_*` is only `10.8 KB` raw / `4.7 KB` gzip. `std.Map`/`std.Set` monomorphs are `15%–23%` of code size. `--lto full` dead-strips unused `.blood` files cleanly, so splitting by entry package cuts size dramatically (`game_gravity.wasm`: `78.6 KB` gzip vs `533 KB` monolithic 2D).

---

## 5. Multi-Agent Workflow & Review Patterns

1. **Disjoint file ownership + isolated `BLOOD_DB` (and `BLOOD_CACHE_DIR`):** Parallel workers must own disjoint files and each use a dedicated `0700` `BLOOD_DB` outside the checkout so they never contend on the store lock. If workers test different compiler binaries or forks, also set `BLOOD_TOOLCHAIN=local` and isolate `BLOOD_CACHE_DIR` per compiler identity.
2. **Audit package seams for dropped wires:** Agents routinely satisfy the type checker at seams by writing `let _ = ...` or `_ => {}` on replay decisions, transport outboxes, or sound cues. Check every discarded return value.
3. **Require multi-frame progression tests:** Single-frame smoke checks passed while a WASM wrapper recreated fresh game state on every frame. Test 120–240 frame progression and reset semantics explicitly.
4. **Harden browser/JS host harnesses:**
   - Tag async callbacks (WebSocket, WebRTC swaps, camera starts) with monotonic generation tokens.
   - Memoise `let cleanupPromise = null` in async teardown (`SIGINT`/`SIGTERM`/timeout/`finally`) so concurrent paths never `process.exit()` before Chrome and temp dirs finish cleaning up.
   - Do not run multiple WebGL2 tabs inside one SwiftShader Chrome process (it serialises on one GPU thread and runs slower). Spawn isolated Chrome workers with LPT scheduling and close via `Browser.close`.
5. **Pair differential replay + multi-seed fuzzing + cross-model code review:** Reproduce every reviewer finding against actual code (fix every real bug, discard pure nitpicks).
