---
name: genealogy-research
description: Conduct evidence-graded, strictly backward-only genealogy research using the Genealogical Proof Standard (GPS), 3x3 source/information/evidence analysis, explicit negative-search logs, visual verification of primary scans, parallel wave subagents, and privacy-gated exports.
---

# Genealogy Research

Run disciplined, backward-only family-history research that pairs professional genealogical proof standards (GPS and *Evidence Explained*) with multi-agent execution, mandatory visual verification of original scans, and deterministic privacy/integrity checks.

Read the deeper guides when needed:
- [Evidence, GPS & Privacy](references/evidence-and-gps.md): 3x3 Evidence Analysis Matrix, proof-level rubric, layered citations, negative-search JSONL schema, auditing family books/trees, and CRAIGEN privacy rules.
- [Wave Orchestration & Packaging](references/wave-orchestration.md): subagent concurrency caps, worker/salvage/compiler brief templates, GEDCOM 7 export options, and clean distribution checklist.
- Deterministic workspace & privacy auditor: `scripts/audit_tree.py` (run `--self-test` or `--root <dir>`).

## Non-Negotiable Rules

1. **Search strictly backward.** List each ancestor's children (names and approximate years from the ancestor's own records) for family reconstruction and disambiguation, and do not research children forward outside the direct line. If a child or sibling record is checked strictly to recover a parent's maiden name, address, or burial plot, cite it solely as evidence for the parent.
2. **Never treat a clue, index, or search snippet as proof.** Visually inspect original handwritten scans (census Form A, civil registers, parish entries, headstone photos) before accepting or rejecting a link. Render PDFs to PNG with `pdftoppm -png -r 300` before visual inspection, and verify every saved image/PDF with magic bytes (`scripts/audit_tree.py`) so disguised HTML block pages fail loudly.
3. **Classify every claim on three separate axes.** Never collapse Source (`Original` / `Derivative` / `Authored`), Information (`Primary` / `Secondary` / `Indeterminate`), and Evidence (`Direct` / `Indirect` / `Negative`). An *original* death certificate still carries *secondary* information for birth age and parents.
4. **Audit authored family books and online trees critically.** Privately printed family histories, memoirs, Ancestry public trees, and Find a Grave user bios are `Authored` works with independence count = 1, even when they repeat a claim on five pages. Separate baptism dates from birth dates, check biological/chronological plausibility, and flag internal contradictions rather than smoothing them over.
5. **Distinguish `UNVERIFIED_ZERO` from `NEGATIVE_EVIDENCE`.** A zero-hit query proves nothing until you verify record survival, field coverage, name/date variants, and run a **positive control** (confirming a known neighbour or sibling appears under the same filter). Log every negative search in `ledgers/negative-searches.jsonl` so future waves do not repeat dead queries or mistake indexing gaps for absence.
6. **Stop cleanly at cold or low-confidence leaves.** Never attach a same-name candidate without corroborating household, spouse, children, locality, or witness links. Mark terminal leaves `cold` or `low_confidence` and record the exact warming record needed (e.g. civil marriage entry ID, parish register range, valuation book).
7. **Protect living people (CRAIGEN / GDPR).** Treat anyone born `< 110` years ago without a verified death record as `living`. Never store SSNs/PPSNs, phone numbers, emails, or exact current private addresses. Do not bulk-scrape modern obituary/condolence sites or publish living survivors' details without explicit user consent. Run `scripts/audit_tree.py --root <dir> --check-privacy` before sharing any output.
8. **Respect delegation and concurrency rules.** Use parallel subagents only when authorised. Cap browser-heavy workers at 4-6 concurrent runs partitioned by surname/archive seam. Enforce **one writer per canonical file**: workers write only to `notes/<worker-id>.md` and append-only ledgers; the coordinator owns canonical tree/ticket files and master dossiers.

## Workspace Layout

Create a dedicated project folder `<ROOT>` (for example `~/Development/lab/<slug>-genealogy`):

```text
<ROOT>/
├── genealogy.md                 # Master report, coverage table, contradictions, warming roadmap
├── tree.json / ancestors.csv    # Structured pedigree export + invariants (optional tree.html)
├── tickets/                     # Per-ancestor JSON records + append-only notes
├── ledgers/
│   ├── negative-searches.jsonl  # Append-only negative search log with positive controls
│   └── rejected-matches.jsonl   # Excluded same-name candidates (prevents re-attaching)
├── nodes/                       # Compiled canonical dossiers (paternal-line.md, maternal-line.md)
├── notes/                       # Raw per-wave subagent reports (w1-..., w2-...)
├── evidence/                    # Verified scans: census/, vital-records/, church/, headstones/, clips/
└── .cache/                      # Disposable HTTP/browser cache (excluded from exports)
```

Use stable entity IDs (with Ahnentafel `A-<n>` stored as a derived display index so pedigree collapse and FAN collateral networks do not break keys). Name verified evidence files with `A<n>` prefixes (for example `A14-A15-1926-Knocknalower-FormA.pdf`) so visual tree builders and manifest scripts attach them cleanly.

## Five-Phase Workflow

### Phase 1: Intake, Scope & Disambiguation
1. Gather the user's known facts, target questions, and any family books, certificates, or photos. Never assume seed clues are error-free (operators often conflate adjacent generations, approximate decades, or remember family lore as fact).
2. Confirm whether the user wants a **research plan only** or **live research execution**; if executing, verify Generations 1-3 first to anchor living/recent relatives and catch conflations early.
3. For regional work (such as Ireland, UK, US, or Poland), pair this workflow with the relevant regional archive reference or specialist skill (for Irish lines, load the `irish-genealogy` skill).

### Phase 2: Wave-Based Research & Primary-Record Verification
1. Work in focused waves partitioned by surname, locality, or archive so parallel workers never hammer the same rate-limited host.
2. Prefer direct archival APIs and primary repositories over general search engines. When hitting Cloudflare/WAF/login portals, record exact lookup pointers or use an authorised browser session — never attempt to bypass CAPTCHAs or access controls.
3. Download full-resolution primary scans directly into `evidence/<category>/`, convert multi-page PDFs with `pdftoppm -png -r 300`, inspect them visually, and quote key fields verbatim alongside layered citations.
4. Log every dead end in `ledgers/negative-searches.jsonl` and every ruled-out namesake in `ledgers/rejected-matches.jsonl`.

### Phase 3: Evidence Correlation & Contradiction Audit
1. Correlate every ancestor across independent record classes (civil, census, church, land, probate, cemetery, newspapers) using the FAN principle (Family, Associates, Neighbours — witnesses, sponsors, informants, next-door households).
2. Assign proof levels (`proved`, `probable`, `possible`, `unresolved`) per claim — never invent decimal AI confidence scores.
3. Document every archival error, OCR/HTR hallucination, age drift, and family-book typo in a dedicated Discrepancies table.

### Phase 4: Compile Dossiers & Interactive Pedigree
1. Compile ascending-order paternal and maternal line dossiers (`nodes/paternal-line.md`, `nodes/maternal-line.md`) with required ancestor fields, layered citations, rejected-candidate appendices, and exact warming evidence for every gap.
2. Write the master `genealogy.md` with executive summary, coverage table, seed-clue verdicts, narrative highlights, discrepancies caught, and prioritised warming roadmap.

### Phase 5: Integrity Check, GEDCOM 7 & Clean Packaging
1. Run `python3 <SKILL_DIR>/scripts/audit_tree.py --root <ROOT> --check-privacy` to verify zero broken dependencies, zero non-cold terminal leaves, valid magic bytes on all `evidence/` files, and zero leaked PII or local paths.
2. When exporting for consumer genealogy apps, emit validated **GEDCOM 7.0** (for example via MIT-licensed `python-gedcom7`) with living individuals redacted (`RESN` / `LIVING` placeholder) unless the user explicitly requests an unredacted private archive.
