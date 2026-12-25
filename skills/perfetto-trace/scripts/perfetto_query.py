#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["perfetto"]
# ///
"""Reusable PerfettoSQL query and tracebox capture helper.

Auto-detects the persistent local ``trace_processor_shell`` binary in
``~/.local/bin/`` (or ``PATH``) so queries run offline without fetching a
binary over the network. Falls back to ``perfetto``'s default binary lookup
only when no local binary is present.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from perfetto.trace_processor import TraceProcessor, TraceProcessorConfig


def _find_binary(name: str) -> str | None:
    local_bin = Path.home() / ".local" / "bin" / name
    if local_bin.is_file():
        return str(local_bin)
    return shutil.which(name)


def _open_tp(trace_path: Path) -> TraceProcessor:
    if not trace_path.is_file():
        raise FileNotFoundError(f"Trace file not found: {trace_path}")
    bin_path = _find_binary("trace_processor_shell")
    config = TraceProcessorConfig(bin_path=bin_path) if bin_path else TraceProcessorConfig()
    return TraceProcessor(trace=str(trace_path), config=config)


def _query_rows(tp: TraceProcessor, sql: str) -> tuple[list[str], list[dict[str, Any]]]:
    it = tp.query(sql)
    cols = list(it._column_names) if hasattr(it, "_column_names") and it._column_names else []
    rows: list[dict[str, Any]] = []
    for row in it:
        data = {k: v for k, v in row.__dict__.items() if not k.startswith("_")}
        if not cols:
            cols = list(data.keys())
        rows.append(data)
    return cols, rows


def _fmt_value(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, float):
        if math.isnan(val) or math.isinf(val):
            return str(val)
        return f"{val:.3f}" if abs(val) < 10000 else f"{val:.1f}"
    return str(val)


def _print_table(cols: list[str], rows: list[dict[str, Any]]) -> None:
    if not cols:
        return
    if not rows:
        print("(0 rows)")
        return
    widths = {c: len(c) for c in cols}
    rendered: list[dict[str, str]] = []
    for row in rows:
        r = {c: _fmt_value(row.get(c)) for c in cols}
        for c in cols:
            if len(r[c]) > widths[c]:
                widths[c] = len(r[c])
        rendered.append(r)
    header = "  ".join(c.ljust(widths[c]) for c in cols)
    sep = "  ".join("-" * widths[c] for c in cols)
    print(header)
    print(sep)
    for r in rendered:
        print("  ".join(r[c].ljust(widths[c]) for c in cols))


def _percentile(sorted_vals: list[float], pct: float) -> float | None:
    if not sorted_vals:
        return None
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = (len(sorted_vals) - 1) * (pct / 100.0)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _emit(payload: Any, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))


def cmd_health(args: argparse.Namespace) -> int:
    sql = (
        "SELECT name, severity, value "
        "FROM stats "
        "WHERE value > 0 AND severity IN ('error', 'data_loss') "
        "ORDER BY severity, value DESC"
    )
    with _open_tp(Path(args.trace)) as tp:
        cols, rows = _query_rows(tp, sql)
    passed = len(rows) == 0
    if args.json:
        _emit({"status": "pass" if passed else "fail", "trace": str(args.trace), "errors": rows}, True)
    else:
        if passed:
            print(f"PASS: {args.trace} (0 stats error/data_loss rows)")
        else:
            print(f"FAIL: {args.trace} ({len(rows)} stats error/data_loss rows)")
            _print_table(cols or ["name", "severity", "value"], rows)
    return 0 if passed else 1


def cmd_summary(args: argparse.Namespace) -> int:
    with _open_tp(Path(args.trace)) as tp:
        _, proc_rows = _query_rows(
            tp,
            "SELECT pid, name FROM process WHERE name IS NOT NULL ORDER BY pid",
        )
        _, proc_count_rows = _query_rows(tp, "SELECT COUNT(*) AS n FROM process")
        _, thread_count_rows = _query_rows(tp, "SELECT COUNT(*) AS n FROM thread")
        _, slice_count_rows = _query_rows(tp, "SELECT COUNT(*) AS n FROM slice")
        _, sched_count_rows = _query_rows(tp, "SELECT COUNT(*) AS n FROM sched")
        _, flow_rows = _query_rows(
            tp,
            """
            SELECT
                COUNT(*) AS flow_count,
                MIN((s2.ts - (s1.ts + s1.dur)) / 1e6) AS min_gap_ms,
                AVG((s2.ts - (s1.ts + s1.dur)) / 1e6) AS avg_gap_ms,
                MAX((s2.ts - (s1.ts + s1.dur)) / 1e6) AS max_gap_ms,
                SUM(CASE WHEN s2.ts < (s1.ts + s1.dur) THEN 1 ELSE 0 END) AS negative_flow_count,
                SUM(CASE WHEN s2.ts < s1.ts THEN 1 ELSE 0 END) AS backward_start_count
            FROM flow f
            JOIN slice s1 ON f.slice_out = s1.id
            JOIN slice s2 ON f.slice_in = s2.id
            """,
        )
        _, counter_rows = _query_rows(
            tp,
            """
            SELECT
                ct.name AS name,
                COUNT(c.id) AS count,
                MIN(c.value) AS min_value,
                MAX(c.value) AS max_value
            FROM counter_track ct
            JOIN counter c ON c.track_id = ct.id
            GROUP BY ct.id, ct.name
            ORDER BY count DESC, ct.name
            """,
        )

    flow_info = flow_rows[0] if flow_rows else {}
    # Normalize SQLite NULLs when flow table is empty.
    flow_summary = {
        "count": int(flow_info.get("flow_count") or 0),
        "min_gap_ms": flow_info.get("min_gap_ms"),
        "avg_gap_ms": flow_info.get("avg_gap_ms"),
        "max_gap_ms": flow_info.get("max_gap_ms"),
        "negative_flow_count": int(flow_info.get("negative_flow_count") or 0),
        "backward_start_count": int(flow_info.get("backward_start_count") or 0),
    }
    payload = {
        "trace": str(args.trace),
        "process_count": int(proc_count_rows[0]["n"]),
        "named_processes": proc_rows,
        "thread_count": int(thread_count_rows[0]["n"]),
        "slice_count": int(slice_count_rows[0]["n"]),
        "sched_count": int(sched_count_rows[0]["n"]),
        "wire_flows": flow_summary,
        "counter_tracks": counter_rows,
    }
    if args.json:
        _emit(payload, True)
        return 0

    print(f"Trace: {args.trace}")
    print(
        f"Processes: {payload['process_count']} ({len(proc_rows)} named)  "
        f"Threads: {payload['thread_count']}  "
        f"Slices: {payload['slice_count']}  "
        f"Sched: {payload['sched_count']}"
    )
    if proc_rows:
        sample = proc_rows[:12]
        names = ", ".join(f"{r['name']}(pid={r['pid']})" for r in sample)
        extra = f" ... (+{len(proc_rows) - len(sample)} more)" if len(proc_rows) > len(sample) else ""
        print(f"Named processes: {names}{extra}")

    print("\nWire Flows:")
    if flow_summary["count"] == 0:
        print("  (none)")
    else:
        print(
            f"  count={flow_summary['count']}  "
            f"min_gap_ms={_fmt_value(flow_summary['min_gap_ms'])}  "
            f"avg_gap_ms={_fmt_value(flow_summary['avg_gap_ms'])}  "
            f"max_gap_ms={_fmt_value(flow_summary['max_gap_ms'])}  "
            f"negative_gap_count={flow_summary['negative_flow_count']}  "
            f"backward_start_count={flow_summary['backward_start_count']}"
        )

    print(f"\nCounter Tracks ({len(counter_rows)}):")
    if counter_rows:
        shown = counter_rows[:30]
        _print_table(["name", "count", "min_value", "max_value"], shown)
        if len(counter_rows) > len(shown):
            print(f"... ({len(counter_rows) - len(shown)} more counter tracks; use --json for full list)")
    else:
        print("  (none)")
    return 0


def cmd_bottlenecks(args: argparse.Namespace) -> int:
    limit = max(1, int(args.limit))
    with _open_tp(Path(args.trace)) as tp:
        _, slowest = _query_rows(
            tp,
            f"""
            SELECT
                COALESCE(p.name, '(unknown)') AS process,
                COALESCE(t.name, '(unknown)') AS thread,
                s.name AS slice,
                s.ts / 1e6 AS start_ms,
                s.dur / 1e6 AS dur_ms
            FROM slice s
            LEFT JOIN thread_track tt ON s.track_id = tt.id
            LEFT JOIN thread t ON tt.utid = t.utid
            LEFT JOIN process p ON t.upid = p.upid
            WHERE s.dur > 0
            ORDER BY s.dur DESC
            LIMIT {limit}
            """,
        )
        _, all_durs = _query_rows(
            tp,
            """
            SELECT
                COALESCE(p.name, '(unknown)') AS process,
                s.name AS slice,
                s.dur / 1e6 AS dur_ms
            FROM slice s
            LEFT JOIN thread_track tt ON s.track_id = tt.id
            LEFT JOIN thread t ON tt.utid = t.utid
            LEFT JOIN process p ON t.upid = p.upid
            WHERE s.dur > 0
            """,
        )

    grouped: dict[tuple[str, str], list[float]] = {}
    for row in all_durs:
        key = (str(row["process"]), str(row["slice"]))
        grouped.setdefault(key, []).append(float(row["dur_ms"]))

    percentiles: list[dict[str, Any]] = []
    for (proc, name), vals in grouped.items():
        vals.sort()
        percentiles.append(
            {
                "process": proc,
                "slice": name,
                "count": len(vals),
                "p50_ms": _percentile(vals, 50.0),
                "p95_ms": _percentile(vals, 95.0),
                "max_ms": vals[-1],
                "avg_ms": sum(vals) / len(vals),
            }
        )
    percentiles.sort(key=lambda r: (r["p95_ms"] or 0.0, r["max_ms"]), reverse=True)

    payload = {
        "trace": str(args.trace),
        "slowest_slices": slowest,
        "slice_percentiles": percentiles[:limit],
    }
    if args.json:
        _emit(payload, True)
        return 0

    print(f"Top {limit} slowest slices:")
    _print_table(["process", "thread", "slice", "start_ms", "dur_ms"], slowest)
    print(f"\nTop {limit} slice names by P95 duration:")
    _print_table(
        ["process", "slice", "count", "p50_ms", "p95_ms", "max_ms", "avg_ms"],
        percentiles[:limit],
    )
    return 0


def cmd_hitches(args: argparse.Namespace) -> int:
    limit = max(1, int(args.limit))
    counter_names = [
        "Wire Bytes payload",
        "Active Bitrate mbps",
        "ABR Target kbps",
        "RTT p50_ms",
    ]
    with _open_tp(Path(args.trace)) as tp:
        _, events = _query_rows(
            tp,
            """
            SELECT
                s.id,
                s.ts,
                s.ts / 1e6 AS ts_ms,
                s.dur / 1e6 AS dur_ms,
                s.name AS event,
                COALESCE(p.name, '(unknown)') AS process,
                COALESCE(t.name, '(unknown)') AS thread,
                s.arg_set_id
            FROM slice s
            LEFT JOIN thread_track tt ON s.track_id = tt.id
            LEFT JOIN thread t ON tt.utid = t.utid
            LEFT JOIN process p ON t.upid = p.upid
            WHERE s.name IN (
                'frame_hitch_gap',
                'frame_pacing_error',
                'drop_event',
                'wire_whole_frame_lost',
                'host_backpressure'
            )
               OR s.name LIKE '%drop_event%'
               OR s.name LIKE '%hitch%'
               OR s.name LIKE '%pacing_error%'
            """,
        )
        arg_sets = sorted({int(e["arg_set_id"]) for e in events if e.get("arg_set_id") is not None})
        args_by_set: dict[int, dict[str, Any]] = {}
        if arg_sets:
            id_list = ",".join(str(i) for i in arg_sets)
            _, arg_rows = _query_rows(
                tp,
                f"SELECT arg_set_id, key, display_value FROM args WHERE arg_set_id IN ({id_list})",
            )
            for ar in arg_rows:
                aset = int(ar["arg_set_id"])
                k = str(ar["key"]).removeprefix("args.")
                args_by_set.setdefault(aset, {})[k] = ar["display_value"]

        counters_by_name: dict[str, list[tuple[int, float]]] = {}
        in_names = ", ".join("'" + n.replace("'", "''") + "'" for n in counter_names)
        _, c_rows = _query_rows(
            tp,
            f"""
            SELECT ct.name AS name, c.ts AS ts, c.value AS value
            FROM counter_track ct
            JOIN counter c ON c.track_id = ct.id
            WHERE ct.name IN ({in_names})
            ORDER BY ct.name, c.ts
            """,
        )
        for cr in c_rows:
            counters_by_name.setdefault(str(cr["name"]), []).append((int(cr["ts"]), float(cr["value"])))

    def nearest_counter(name: str, ts: int) -> dict[str, Any] | None:
        series = counters_by_name.get(name)
        if not series:
            return None
        best_ts, best_val = min(series, key=lambda pair: abs(pair[0] - ts))
        return {"value": best_val, "delta_ms": (best_ts - ts) / 1e6}

    def severity_score(ev: dict[str, Any]) -> tuple[int, float]:
        ev_args = ev.get("args", {})
        if ev["event"] == "frame_hitch_gap":
            gap = float(ev_args.get("inter_frame_gap_us") or 0.0)
            return (3, gap)
        if ev["event"] == "frame_pacing_error":
            err = abs(float(ev_args.get("pacing_error_us") or 0.0))
            return (2, err)
        if ev["event"] in ("drop_event", "wire_whole_frame_lost", "host_backpressure"):
            return (1, float(ev["dur_ms"] or 0.0))
        return (0, float(ev["dur_ms"] or 0.0))

    enriched: list[dict[str, Any]] = []
    for e in events:
        ts = int(e["ts"])
        ev_args = args_by_set.get(int(e["arg_set_id"]), {}) if e.get("arg_set_id") is not None else {}
        nearest = {name: nearest_counter(name, ts) for name in counter_names}
        item = {
            "event": e["event"],
            "ts_ms": e["ts_ms"],
            "dur_ms": e["dur_ms"],
            "process": e["process"],
            "thread": e["thread"],
            "frame_id": ev_args.get("frame_id"),
            "inter_frame_gap_us": ev_args.get("inter_frame_gap_us"),
            "pacing_error_us": ev_args.get("pacing_error_us"),
            "detail": ev_args.get("detail"),
            "args": ev_args,
            "nearest_counters": nearest,
        }
        enriched.append(item)

    enriched.sort(key=severity_score, reverse=True)
    shown = enriched[:limit]

    if args.json:
        _emit({"trace": str(args.trace), "total_events": len(enriched), "events": shown}, True)
        return 0

    print(f"Hitch / pacing / drop events: {len(enriched)} total (showing {len(shown)})")
    table_rows = []
    for item in shown:
        nc = item["nearest_counters"]
        table_rows.append(
            {
                "event": item["event"],
                "ts_ms": item["ts_ms"],
                "frame_id": item["frame_id"],
                "gap_us": item["inter_frame_gap_us"],
                "pacing_err_us": item["pacing_error_us"],
                "wire_bytes": nc["Wire Bytes payload"]["value"] if nc["Wire Bytes payload"] else None,
                "bitrate_mbps": nc["Active Bitrate mbps"]["value"] if nc["Active Bitrate mbps"] else None,
                "abr_kbps": nc["ABR Target kbps"]["value"] if nc["ABR Target kbps"] else None,
                "rtt_p50_ms": nc["RTT p50_ms"]["value"] if nc["RTT p50_ms"] else None,
            }
        )
    _print_table(
        [
            "event",
            "ts_ms",
            "frame_id",
            "gap_us",
            "pacing_err_us",
            "wire_bytes",
            "bitrate_mbps",
            "abr_kbps",
            "rtt_p50_ms",
        ],
        table_rows,
    )
    return 0


def cmd_rune_align(args: argparse.Namespace) -> int:
    limit = max(1, int(args.limit))
    # Explicit ON clauses prevent SQLite USING(utid) shadowing across the two thread joins.
    sql = f"""
        WITH slowest_viewer AS (
            SELECT
                v.id AS v_id,
                v.name AS v_slice,
                vth.name AS v_thread,
                v.ts AS v_ts,
                v.dur AS v_dur
            FROM slice v
            JOIN thread_track vt ON v.track_id = vt.id
            JOIN thread vth ON vt.utid = vth.utid
            WHERE vth.name LIKE 'Viewer Frame Pipeline%'
              AND v.dur > 0
            ORDER BY v.dur DESC
            LIMIT 25
        )
        SELECT
            sv.v_thread AS viewer_thread,
            sv.v_slice AS viewer_slice,
            sv.v_ts / 1e6 AS viewer_start_ms,
            sv.v_dur / 1e6 AS viewer_dur_ms,
            rp.name AS rune_process,
            rt.name AS rune_thread,
            r.name AS rune_slice,
            r.ts / 1e6 AS rune_start_ms,
            r.dur / 1e6 AS rune_dur_ms,
            (MIN(sv.v_ts + sv.v_dur, r.ts + r.dur) - MAX(sv.v_ts, r.ts)) / 1e6 AS overlap_ms
        FROM slowest_viewer sv
        JOIN slice r
          ON r.ts < sv.v_ts + sv.v_dur
         AND r.ts + r.dur > sv.v_ts
        JOIN thread_track rtt ON r.track_id = rtt.id
        JOIN thread rt ON rtt.utid = rt.utid
        JOIN process rp ON rt.upid = rp.upid
        WHERE rp.name LIKE 'Rune:%'
          AND rt.name IN ('UI', 'GPU', 'EffectWarm', 'PresentWorker')
        ORDER BY sv.v_dur DESC, overlap_ms DESC, r.dur DESC
        LIMIT {limit}
    """
    with _open_tp(Path(args.trace)) as tp:
        cols, rows = _query_rows(tp, sql)
    if args.json:
        _emit({"trace": str(args.trace), "overlaps": rows}, True)
        return 0
    if not rows:
        print(f"No overlapping Rune slices found for the slowest Viewer Frame Pipeline slices in {args.trace}")
        return 0
    _print_table(cols, rows)
    return 0


def cmd_sql(args: argparse.Namespace) -> int:
    with _open_tp(Path(args.trace)) as tp:
        cols, rows = _query_rows(tp, args.query)
    if args.json:
        _emit({"trace": str(args.trace), "columns": cols, "rows": rows}, True)
        return 0
    _print_table(cols, rows)
    return 0


def _build_tracebox_config(duration_s: float, period_ms: int, ftrace: bool) -> str:
    duration_ms = max(100, int(round(duration_s * 1000)))
    period_ms = max(10, int(period_ms))
    data_sources = [
        f"""data_sources: {{
    config {{
        name: "linux.process_stats"
        target_buffer: 0
        process_stats_config {{
            scan_all_processes_on_start: true
            record_thread_names: true
            proc_stats_poll_ms: {period_ms}
        }}
    }}
}}""",
        f"""data_sources: {{
    config {{
        name: "linux.sys_stats"
        target_buffer: 0
        sys_stats_config {{
            meminfo_period_ms: {period_ms}
            stat_period_ms: {period_ms}
            cpufreq_period_ms: {period_ms}
        }}
    }}
}}""",
    ]
    if ftrace:
        data_sources.append(
            """data_sources: {
    config {
        name: "linux.ftrace"
        target_buffer: 0
        ftrace_config {
            ftrace_events: "sched/sched_switch"
            ftrace_events: "sched/sched_waking"
            ftrace_events: "sched/sched_wakeup"
        }
    }
}"""
        )
    return (
        "buffers: {\n"
        "    size_kb: 32768\n"
        "    fill_policy: RING_BUFFER\n"
        "}\n"
        f"duration_ms: {duration_ms}\n"
        + "\n".join(data_sources)
        + "\n"
    )


def cmd_capture_sys(args: argparse.Namespace) -> int:
    tracebox = _find_binary("tracebox")
    if not tracebox:
        print("Error: tracebox not found in ~/.local/bin or PATH", file=sys.stderr)
        return 1

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cfg = _build_tracebox_config(args.duration_s, args.period_ms, args.ftrace)

    timeout_s = max(15.0, float(args.duration_s) + 15.0)
    try:
        proc = subprocess.run(
            [tracebox, "-c", "-", "--txt", "-o", str(out_path)],
            input=cfg,
            text=True,
            capture_output=True,
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        print(f"Error: tracebox timed out after {timeout_s:.1f}s: {exc}", file=sys.stderr)
        return 1

    if proc.returncode != 0:
        sys.stderr.write(proc.stderr)
        print(f"Error: tracebox exited with code {proc.returncode}", file=sys.stderr)
        return proc.returncode or 1

    if not out_path.is_file() or out_path.stat().st_size == 0:
        print(f"Error: tracebox produced no output at {out_path}", file=sys.stderr)
        return 1

    with _open_tp(out_path) as tp:
        _, proc_rows = _query_rows(tp, "SELECT COUNT(*) AS n FROM process")
        _, sched_rows = _query_rows(tp, "SELECT COUNT(*) AS n FROM sched")
        _, stat_err_rows = _query_rows(
            tp,
            "SELECT name, severity, value FROM stats "
            "WHERE value > 0 AND severity IN ('error', 'data_loss')",
        )

    process_count = int(proc_rows[0]["n"])
    sched_count = int(sched_rows[0]["n"])
    failures: list[str] = []
    if process_count == 0:
        failures.append("Recorded trace has process_count == 0 (no process telemetry captured).")
    if args.ftrace and sched_count == 0:
        failures.append(
            "Requested --ftrace but recorded trace has sched_count == 0. "
            "Check /sys/kernel/tracing permissions (tracebox often exits 0 even when ftrace access is denied)."
        )

    payload = {
        "status": "fail" if failures else "pass",
        "output": str(out_path),
        "bytes": out_path.stat().st_size,
        "duration_s": args.duration_s,
        "period_ms": args.period_ms,
        "ftrace_requested": bool(args.ftrace),
        "process_count": process_count,
        "sched_count": sched_count,
        "stats_errors": stat_err_rows,
        "failures": failures,
    }
    if args.json:
        _emit(payload, True)
    else:
        status = "FAIL" if failures else "PASS"
        print(
            f"{status}: {out_path} ({payload['bytes']} bytes) "
            f"processes={process_count} sched={sched_count} stats_errors={len(stat_err_rows)}"
        )
        for msg in failures:
            print(f"ERROR: {msg}", file=sys.stderr)
    return 1 if failures else 0


def build_parser() -> argparse.ArgumentParser:
    json_parent = argparse.ArgumentParser(add_help=False)
    json_parent.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output",
    )

    parser = argparse.ArgumentParser(
        description="PerfettoSQL query and tracebox system capture helper.",
        parents=[json_parent],
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_health = sub.add_parser(
        "health",
        parents=[json_parent],
        help="Check stats for error/data_loss rows (exits 1 if any found)",
    )
    p_health.add_argument("trace", help="Path to Perfetto trace (.pftrace or .json)")
    p_health.set_defaults(func=cmd_health)

    p_summary = sub.add_parser(
        "summary",
        parents=[json_parent],
        help="Summarize processes, threads, slices, wire flows, and counters",
    )
    p_summary.add_argument("trace", help="Path to Perfetto trace (.pftrace or .json)")
    p_summary.set_defaults(func=cmd_summary)

    p_bottlenecks = sub.add_parser(
        "bottlenecks",
        parents=[json_parent],
        help="Top slowest slices and P50/P95/max duration per slice name",
    )
    p_bottlenecks.add_argument("trace", help="Path to Perfetto trace (.pftrace or .json)")
    p_bottlenecks.add_argument("--limit", type=int, default=10, help="Max rows per section (default: 10)")
    p_bottlenecks.set_defaults(func=cmd_bottlenecks)

    p_hitches = sub.add_parser(
        "hitches",
        parents=[json_parent],
        help="Worst frame_hitch_gap, frame_pacing_error, and drop markers with nearest counters",
    )
    p_hitches.add_argument("trace", help="Path to Perfetto trace (.pftrace or .json)")
    p_hitches.add_argument("--limit", type=int, default=10, help="Max rows (default: 10)")
    p_hitches.set_defaults(func=cmd_hitches)

    p_rune = sub.add_parser(
        "rune-align",
        parents=[json_parent],
        help="Join Rune UI/GPU/EffectWarm/PresentWorker slices overlapping slowest Viewer slices",
    )
    p_rune.add_argument("trace", help="Path to Perfetto trace (.pftrace or .json)")
    p_rune.add_argument("--limit", type=int, default=15, help="Max rows (default: 15)")
    p_rune.set_defaults(func=cmd_rune_align)

    p_sql = sub.add_parser(
        "sql",
        parents=[json_parent],
        help="Execute arbitrary PerfettoSQL against a trace",
    )
    p_sql.add_argument("trace", help="Path to Perfetto trace (.pftrace or .json)")
    p_sql.add_argument("query", help="PerfettoSQL query string")
    p_sql.set_defaults(func=cmd_sql)

    p_cap = sub.add_parser(
        "capture-sys",
        parents=[json_parent],
        help="Capture Linux process_stats/sys_stats (and optional --ftrace) with tracebox and validate output",
    )
    p_cap.add_argument("output", help="Output .pftrace path")
    p_cap.add_argument("--duration-s", type=float, default=5.0, help="Capture duration in seconds (default: 5)")
    p_cap.add_argument("--period-ms", type=int, default=100, help="Polling period in ms (default: 100)")
    p_cap.add_argument("--ftrace", action="store_true", help="Also request linux.ftrace sched events")
    p_cap.set_defaults(func=cmd_capture_sys)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
