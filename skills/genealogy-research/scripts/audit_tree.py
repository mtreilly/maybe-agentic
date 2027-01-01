#!/usr/bin/env python3
"""Deterministic integrity, media-magic, and privacy auditor for genealogy workspaces.

Zero third-party dependencies (Python 3 stdlib only).

Usage:
  audit_tree.py --root <dir> [--check-privacy] [--strict] [--json]
  audit_tree.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

IMAGE_MAGIC = (
    (b"\xff\xd8\xff", "jpeg"),
    (b"\x89PNG\r\n\x1a\n", "png"),
    (b"GIF87a", "gif"),
    (b"GIF89a", "gif"),
)
PDF_MAGIC = b"%PDF-"
HTML_SNIFF = re.compile(rb"^\s*(?:<!doctype\s+html|<html\b|<head\b|<\?xml)", re.I)

PRIVACY_PATTERNS = (
    ("ssn", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("ppsn", re.compile(r"\b\d{7}[A-Z]{1,2}\b")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("local_path", re.compile(r"(?:/Users/|/home/|/tmp/|C:\\Users\\)")),
    ("internal_note_ref", re.compile(r"\bnotes/w\d+[\w.-]*\.md\b")),
)

TEXT_SCAN_EXTS = {".md", ".txt", ".csv", ".json", ".ged", ".html"}
MEDIA_EXTS = {".pdf", ".jpg", ".jpeg", ".png", ".gif", ".webp"}
SKIP_DIRS = {".cache", ".git", "notes", "comms", "tickets"}


def sniff_media(path: Path) -> tuple[str | None, str | None]:
    """Return (detected_type, error_message) for a media/evidence file."""
    try:
        head = path.read_bytes()[:64]
    except OSError as exc:
        return None, f"unreadable file: {exc}"
    if not head:
        return None, "empty 0-byte file"
    if HTML_SNIFF.match(head):
        return "html", "HTML/XML error or block page disguised as media"
    if head.startswith(PDF_MAGIC):
        return "pdf", None
    if len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp", None
    for magic, label in IMAGE_MAGIC:
        if head.startswith(magic):
            return label, None
    return "unknown", f"unrecognised file header: {head[:12]!r}"


def audit_tree_graph(root: Path) -> tuple[list[str], list[str], dict]:
    """Validate ticket/tree.json dependency graph and terminal leaf status."""
    errors: list[str] = []
    warnings: list[str] = []
    stats: dict = {"nodes": 0, "terminal_leaves": 0}

    nodes: dict[str, dict] = {}
    tickets_dir = root / "tickets"
    tree_json = root / "tree.json"

    if tickets_dir.is_dir():
        for tf in sorted(tickets_dir.glob("*.json")):
            try:
                data = json.loads(tf.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"invalid ticket JSON {tf.name}: {exc}")
                continue
            tid = data.get("id")
            if not tid:
                errors.append(f"ticket missing id: {tf.name}")
                continue
            nodes[tid] = data
    elif tree_json.is_file():
        try:
            payload = json.loads(tree_json.read_text(encoding="utf-8"))
            for item in payload.get("ancestors", payload.get("nodes", [])):
                if isinstance(item, dict) and item.get("id"):
                    nodes[item["id"]] = item
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid tree.json: {exc}")

    stats["nodes"] = len(nodes)
    if not nodes:
        warnings.append("no tickets/*.json or tree.json found to audit graph")
        return errors, warnings, stats

    for tid, node in nodes.items():
        deps = node.get("dependsOn") or ([node["childId"]] if node.get("childId") else [])
        parents = node.get("blocks") or node.get("parentIds") or []
        for dep in deps:
            if dep not in nodes:
                errors.append(f"{tid}: broken dependency {dep!r}")
        for parent in parents:
            if parent not in nodes:
                errors.append(f"{tid}: broken parent reference {parent!r}")
        if not parents:
            stats["terminal_leaves"] += 1
            status = node.get("status", "open")
            if status not in {"cold", "low_confidence"}:
                warnings.append(f"{tid}: terminal leaf has status {status!r} (expected cold or low_confidence)")

    return errors, warnings, stats


def audit_media(root: Path) -> tuple[list[str], list[str], int]:
    """Verify every file under evidence/ or records/ has valid binary magic bytes."""
    errors: list[str] = []
    warnings: list[str] = []
    checked = 0
    for folder_name in ("evidence", "records"):
        folder = root / folder_name
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*")):
            if not path.is_file():
                continue
            ext = path.suffix.lower()
            if ext not in MEDIA_EXTS:
                continue
            checked += 1
            kind, err = sniff_media(path)
            rel = path.relative_to(root)
            if err:
                errors.append(f"{rel}: {err}")
            elif ext == ".pdf" and kind != "pdf":
                errors.append(f"{rel}: extension is .pdf but content is {kind}")
            elif ext in {".jpg", ".jpeg", ".png", ".gif", ".webp"} and kind == "pdf":
                warnings.append(f"{rel}: image extension holds PDF content")
    return errors, warnings, checked


def audit_ledgers(root: Path) -> tuple[list[str], int]:
    """Validate append-only JSONL ledgers if present."""
    errors: list[str] = []
    rows = 0
    ledgers = root / "ledgers"
    if not ledgers.is_dir():
        return errors, rows
    for jf in sorted(ledgers.glob("*.jsonl")):
        for lineno, raw in enumerate(jf.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"{jf.relative_to(root)}:{lineno}: invalid JSON ({exc})")
                continue
            if not isinstance(obj, dict):
                errors.append(f"{jf.relative_to(root)}:{lineno}: expected JSON object")
                continue
            rows += 1
    return errors, rows


def audit_privacy(root: Path) -> list[str]:
    """Scan exportable text files for leaked PII or internal agent paths."""
    findings: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.suffix.lower() not in TEXT_SCAN_EXTS:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for label, pat in PRIVACY_PATTERNS:
                if pat.search(line):
                    findings.append(f"{rel}:{lineno}: potential {label} leak")
    return findings


def run_audit(root: Path, check_privacy: bool = False, strict: bool = False) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    g_err, g_warn, g_stats = audit_tree_graph(root)
    m_err, m_warn, media_count = audit_media(root)
    l_err, ledger_rows = audit_ledgers(root)
    errors.extend(g_err + m_err + l_err)
    warnings.extend(g_warn + m_warn)

    privacy_findings: list[str] = []
    if check_privacy:
        privacy_findings = audit_privacy(root)
        errors.extend(privacy_findings)

    if strict:
        errors.extend(f"strict-warning: {w}" for w in warnings)

    return {
        "root": str(root),
        "ok": len(errors) == 0,
        "stats": {**g_stats, "media_checked": media_count, "ledger_rows": ledger_rows},
        "errors": errors,
        "warnings": warnings,
    }


def self_test() -> int:
    """Plant realistic defects to prove every check fails when broken and passes when clean."""
    with tempfile.TemporaryDirectory(prefix="genealogy-audit-test-") as tmp:
        root = Path(tmp)
        (root / "tickets").mkdir()
        (root / "evidence" / "census").mkdir(parents=True)
        (root / "ledgers").mkdir()

        # 1. Clean baseline
        (root / "tickets" / "A-1.json").write_text(
            json.dumps({"id": "A-1", "status": "living", "dependsOn": [], "blocks": ["A-2"]}),
            encoding="utf-8",
        )
        (root / "tickets" / "A-2.json").write_text(
            json.dumps({"id": "A-2", "status": "cold", "dependsOn": ["A-1"], "blocks": []}),
            encoding="utf-8",
        )
        (root / "evidence" / "census" / "A2-1926.pdf").write_bytes(b"%PDF-1.7\n%clean\n")
        (root / "ledgers" / "negative-searches.jsonl").write_text(
            json.dumps({"search_id": "NS-1", "classification": "UNVERIFIED_ZERO"}) + "\n",
            encoding="utf-8",
        )
        (root / "genealogy.md").write_text("# Clean report\nNo private leaks.\n", encoding="utf-8")

        clean = run_audit(root, check_privacy=True, strict=True)
        assert clean["ok"], f"expected clean pass, got: {clean}"

        # 2. Plant disguised HTML block page, broken dep, non-cold leaf, and PII leak
        (root / "evidence" / "census" / "A2-block.jpg").write_bytes(b"<!DOCTYPE html><html>403</html>")
        (root / "tickets" / "A-2.json").write_text(
            json.dumps({"id": "A-2", "status": "partial", "dependsOn": ["A-99"], "blocks": []}),
            encoding="utf-8",
        )
        (root / "genealogy.md").write_text(
            "Leaked jane@example.com and /Users/alice/notes/w1-test.md\n", encoding="utf-8"
        )
        broken = run_audit(root, check_privacy=True, strict=True)
        assert not broken["ok"], "expected planted defects to fail"
        joined = "\n".join(broken["errors"])
        for needle in ("HTML/XML error", "broken dependency", "terminal leaf", "email leak", "local_path leak"):
            assert needle in joined, f"missing expected defect {needle!r} in:\n{joined}"

    print("audit_tree.py --self-test: OK (clean pass + 5 planted defects caught)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a genealogy workspace for graph, media, and privacy integrity.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Workspace root directory")
    parser.add_argument("--check-privacy", action="store_true", help="Scan exportable text files for PII/local paths")
    parser.add_argument("--strict", action="store_true", help="Treat warnings (e.g. non-cold leaves) as errors")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")
    parser.add_argument("--self-test", action="store_true", help="Run planted-defect self-test")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    result = run_audit(args.root.resolve(), check_privacy=args.check_privacy, strict=args.strict)
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        status = "OK" if result["ok"] else "FAILED"
        print(f"Audit {status}: {result['root']} ({result['stats']})")
        for w in result["warnings"]:
            print(f"  WARN: {w}")
        for e in result["errors"]:
            print(f"  ERR:  {e}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
