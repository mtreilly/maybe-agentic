---
name: perfetto-trace
description: Query, validate, and capture Perfetto traces with PerfettoSQL and `tracebox` to diagnose latency spikes, frame drops, hitches, UI/GPU jank, audio glitches, or Linux system/process telemetry across `plugged-in`, `plugged-in-desktop`, `somewhere-desktop`, `rune`, `shelf`, and `io-fabric`.
---

# Perfetto Trace

Use the bundled [scripts/perfetto_query.py](scripts/perfetto_query.py) helper (PEP 723, runs offline via `uv run` using `~/.local/bin/trace_processor_shell` and `~/.local/bin/tracebox`). All subcommands accept `--json` for machine-readable output.

## Rules

- **Run `health` first.** Reject or flag any trace with `stats` rows where `value > 0 AND severity IN ('error', 'data_loss')` before trusting timings.
- **Never trust `tracebox` exit code 0 for `ftrace`.** Non-root Linux sessions cannot read `/sys/kernel/tracing`, so `tracebox` can exit 0 with zero `sched` rows. Always validate the recorded `.pftrace` (built into `capture-sys`).
- **Keep traces timing, counters, and IDs only.** Do not emit payloads, prompts, secrets, clipboard text, or user content into trace args or names.
- **Use native kernel tracing on macOS.** Linux `tracebox` / `linux.ftrace` only covers Linux; on macOS, pair app-emitted Perfetto JSON/pftrace with `os_signpost` + Instruments.
- **Do not link C++ `perfetto-sdk` into `#![forbid(unsafe_code)]` Rust crates.** Emit pure-Rust Chrome/Perfetto trace JSON (or merge offline) instead.

## Quickstart: Capture and Export

```sh
# Merged host + viewer + optional Rune UI trace
plugged-in-bench analyze-trace --perfetto-out /tmp/merged.perfetto.json --rune-trace /tmp/rune.json

# Capture Rune viewer UI/GPU/PresentWorker spans directly from desktop app
plugged-in-desktop --rune-trace-out /tmp/rune.json

# Benchmark io-fabric transport with Perfetto export
io-fabric bench --perfetto-out /tmp/io-fabric.perfetto.json

# Capture Linux process_stats + sys_stats (and validate with trace_processor_shell)
uv run ~/.agents/skills/perfetto-trace/scripts/perfetto_query.py capture-sys /tmp/sys.pftrace --duration-s 5 --period-ms 100

# Add kernel sched events (fails loudly with exit 1 if /sys/kernel/tracing is denied)
uv run ~/.agents/skills/perfetto-trace/scripts/perfetto_query.py capture-sys /tmp/sys_sched.pftrace --duration-s 5 --ftrace
```

Open any `.perfetto.json` or `.pftrace` interactively at [ui.perfetto.dev](https://ui.perfetto.dev) (local browser upload; traces stay client-side).

## Query Presets

Set a shortcut or call the script path directly (`skills/perfetto-trace/scripts/perfetto_query.py` in `maybe-agentic`, `~/.agents/skills/perfetto-trace/scripts/perfetto_query.py` after install):

```sh
PQ=~/.agents/skills/perfetto-trace/scripts/perfetto_query.py

# 1. Always validate trace integrity first (exits 1 on error/data_loss)
uv run "$PQ" health /tmp/merged.perfetto.json --json

# 2. High-level inventory: processes, threads, slices, wire flows, counter tracks
uv run "$PQ" summary /tmp/merged.perfetto.json

# 3. Slowest individual slices + P50/P95/max duration per (process, slice)
uv run "$PQ" bottlenecks /tmp/merged.perfetto.json --limit 10

# 4. Worst frame_hitch_gap, frame_pacing_error, and drop markers + nearest counters
uv run "$PQ" hitches /tmp/merged.perfetto.json --limit 10

# 5. Cross-process join: Rune UI/GPU/EffectWarm/PresentWorker overlapping slowest Viewer slices
uv run "$PQ" rune-align /tmp/merged.perfetto.json --limit 15

# 6. Arbitrary PerfettoSQL
uv run "$PQ" sql /tmp/merged.perfetto.json "SELECT name, COUNT(*) AS n FROM slice GROUP BY name ORDER BY n DESC LIMIT 20" --json
```

## Notes

- When writing cross-process joins in PerfettoSQL, use explicit `ON` clauses (for example `JOIN thread rt ON rtt.utid = rt.utid`) rather than repeated `USING(utid)` clauses, which shadow earlier columns in SQLite.
- `health` reports `data_loss` or `error` rows from `stats`; if a `.pftrace` looks sparse despite `health` passing, check `summary` for `process_count`, `slice_count`, and `sched_count`.
