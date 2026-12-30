---
name: blood-engineering
description: Build, optimise, test, and review Blood (v0.0.28+) projects with fast incremental dev loops, verdict-cache tagging, thin-vs-full LTO/PGO/WASM tuning, and static hygiene gates. Complements the built-in `blood` language skill.
---

# Blood Engineering

Field playbook for building, optimising, and maintaining Blood `0.0.28+` workspaces. Pair this with the compiler's own skill (`~/.blood/default/share/skill/SKILL.md`) and offline docs (`blood guide <topic>`, `blood map --sig 'std.*'`, `blood show --docs <sym>`).

Read the deeper references when you need specifics:
- [Full Field Manual](references/manual.md): syntax/ownership/parity traps, measured build/cache costs, native + WASM + PGO + `wasm-opt` performance playbook, and multi-agent review patterns.
- [Static Hygiene Gate Blueprint](references/hygiene-gate.md): 8 concrete rules to encode into a `<100ms` static checker, 4-tier `Makefile`, and CI so dev-loop speed never regresses.

## Non-Negotiable Rules

1. **Unlearn Rust and TypeScript syntax.** No `use`, `impl`, `self`, `let mut`, `as`, `::`, or `/* */`. Use qualified dot paths (`core.math.sin`), free methods (`pub fn Foo.bar(mut me: Foo)`), bare mutable `let`, `.to_f64()`, call-site `mut`/`move` modes, and `//` comments only.
2. **Use Blood's persistent default store.** Never invent throwaway `BLOOD_DB=/tmp/blood-db-*` or `mktemp -d` DBs in normal dev loops (cold DBs are `64×` slower: `2.58s` vs `0.04s` incremental `check`). Only isolate `BLOOD_DB` for parallel subagents or parallel build targets, always **outside the Git checkout** and **`chmod 0700`** (Blood refuses DBs inside checkouts and group-writable `0775` directories).
3. **Rely on one-shot runs (do not use `blood daemon`).** Blood retired `compiler/drive/daemon` after `v0.0.25` in favour of fast one-shot persistent-store runs (`~0.04s–0.2s` warm incremental `blood check`). Drop stale `BLOOD_DAEMON=1` / `blood daemon start` commands from scripts.
4. **Target packages, never `.blood` files, in `blood test`.** Run `blood test pkg/<name>` (`0.18s–1.05s`), never `blood test pkg/<name>/file.blood` (`5.1s–5.7s` call-graph reachability scan).
5. **Tag uncacheable and fuzz tests.** Put `@tag("fuzz")` on `(seed: u64)` tests and `@tag("uncached")` on any test using `extern service` FFI, `std.perf.now_ns()`, or `fork {`. Even one uncached test forces its entire cohort to re-emit and link on every run. Inner loops run `blood test --skip-tag fuzz,uncached` (`0.05s` repeat for 318 pure tests); release/CI runs plain `blood test`.
6. **Split LTO by tier.** Use `--dev` (`1.28s`) or `--release --opt z --lto thin` (`1.34s` incremental) for dev, watchers, and PR checks. Reserve `--lto full` (`10s–16s`, `80%–92%` single-threaded `wasm-ld`) and Binaryen `wasm-opt --converge` for `pre-push`, `dist`, and release benchmarks.
7. **Do not run `--engine vm` on simulation or physics suites.** VM hits fuel trap 7 (`66s+` on 19 game tests). Use native `blood test` for compute suites; reserve `--engine vm` for `std.Tape` property shrinking, fibers, or `--trace`.
8. **Query `std` before hand-rolling.** Check `blood map --sig 'std.*'` and `blood guide packages` first (`std.simd`, `std.compress.deflate`, `std.crypto.sha256`, `std.json`, `std.f64.{sin,cos}` are built in).
9. **Guard hot loops and safety boundaries.** Wrap intentional wrapping math in `@overflow(wrap)`, write bounds checks as `offset > len || len - offset < size`, cap `f32` decrement loops (`2^26 - 1.0 == 2^26`), eliminate `large_copy_struct` (`> 64 B` `@derive(Copy)`), and enforce `@budget(max_heap_allocs: 0, max_buffer_copies: 0)` in private test wrappers.
10. **Encode these rules in executable checks.** Do not leave dev-loop rules only in prose. Put a `<100ms` static hygiene script (with `--self-test`) in every `Makefile` tier and CI job.

## Recommended 4-Tier Dev Loop

Adopt a 4-tier `Makefile` (with `SHELL := /usr/bin/env bash`, `.SHELLFLAGS := -euo pipefail -c`, `PLAN=1` dry-run, and strict `BASE=<ref>` validation):

| Tier | Command | What It Runs | Typical Time |
|---|---|---|---:|
| **Check** | `make check` | Hygiene gate + `blood check` + changed-packages `blood test --skip-tag fuzz,uncached pkg/<name>` | `~1.8s` |
| **Dev** | `make dev` | Hygiene gate + changed-packages pure tests + incremental `--opt z --lto thin` build + fast smoke (`--app-only`) | `~3.5s` |
| **Smoke** | `make smoke` | `check` + direct-dependant packages pure tests + parallel thin-LTO targets + full smoke + differential parity | `~6–10s` |
| **Targeted** | `make targeted` | `smoke` + `blood lint` + filtered E2E for only changed scenes/modules | `~12–15s` |
| **Pre-push / Dist** | `make pre-push` / `make dist` | Full `blood test` (incl. `fuzz` & `uncached`) + `--lto full` + `wasm-opt --converge` + full E2E / release binaries | release cut |

## Profiling Before Optimising

Measure with Blood's built-in profilers before editing hot code:

```sh
# Compiler and linker phase breakdown
blood --self-profile build <entry> --release --opt z --lto thin -o /tmp/out.wasm

# Test phase timings and slowest tests
BLOOD_TEST_PROFILE=1 blood test --slowest 15

# Runtime line hotspots, heap allocations, remaining bounds/overflow traps, and asm
blood profile <entry> --lines
blood profile <entry> --alloc --heap-live
blood profile <entry> --static
blood profile <entry> --fn <substr> --asm

# Regression-checked microbenchmarks (exits 2 on regression)
blood bench --save base && blood bench --compare base
```

For clean flag A/B sweeps (`--opt`, `--lto`, `--pgo`), isolate `BLOOD_DB`, set `BLOOD_OBJ_CACHE=0`, interleave rounds, and assert deterministic evolving sinks.
