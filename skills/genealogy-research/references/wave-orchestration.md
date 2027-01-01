# Wave Orchestration, Dossiers & Packaging

Operational patterns for multi-agent genealogy runs, dossier compilation, GEDCOM 7 export, and clean distribution.

## 1. Concurrency & Wave Sizing

- **Cap browser-heavy workers at 4-6 concurrent subagents** to avoid tripping shared-IP rate limits on search engines and archives.
- **Partition each wave cleanly** by surname, region, or archive seam (e.g. Worker 1 = NAI census API for Surname A; Worker 2 = Griffith's/Tithe for Townland B; Worker 3 = UK/US diaspora for Branch C) so two workers never hammer the same endpoint.
- **Single-writer discipline:** Parallel workers write *only* to `notes/<worker-id>.md` and append-only JSONL ledgers (`ledgers/negative-searches.jsonl`, `ledgers/rejected-matches.jsonl`). The coordinator merges verified findings into canonical `tickets/`, `tree.json`, and `genealogy.md`.
- **Never wait in a shell sleep loop.** Launch parallel subagents/delegates asynchronously and let completion notifications wake you.

## 2. Subagent Brief Templates

### Research Worker Brief
```text
Target(s): <IDs, known facts, open questions, and exact conflicts to test>.
Do NOT conflate with: <ruled-out namesakes from ledgers/rejected-matches.jsonl>.

Priority tasks:
1. <Direct archival API or repository check #1>
2. <Direct archival API or repository check #2>
3. <Optional 1-gen-back lead if primary link is proven>

Strict rules:
- Search strictly backward. List children only for household reconstruction; do not trace children forward.
- Prefer direct archives/APIs over general search engines. Stop on HTTP 403/429 or CAPTCHAs; never bypass access controls.
- Save every verified full-resolution scan immediately to <ROOT>/evidence/<category>/A<n>-<slug>.<ext>.
- Render PDFs with `pdftoppm -png -r 300` and inspect handwritten scans visually before accepting or rejecting a link.
- Classify every claim on 3 axes (Source / Information / Evidence) and assign proof level (proved / probable / possible / unresolved).
- Log negative searches with positive controls to ledgers/negative-searches.jsonl; log excluded namesakes to ledgers/rejected-matches.jsonl.
- Keep living-person details minimal (no emails, phones, SSNs/PPSNs, or private street addresses).

Output: Write a full sourced report to <ROOT>/notes/<worker-id>.md and return a concise summary.
```

### Salvage-Resume Brief (When a Worker Hits Timeout)
```text
STOP — do not run any further web searches or archive requests.
Synthesise everything already retrieved into <ROOT>/notes/<worker-id>.md:
- Exact URLs, record IDs, verbatim transcriptions, and 3x3 evidence classifications
- Discrepancies caught and ruled-out namesakes
- Negative searches already performed (with coverage/positive-control notes)
- Exact warming record needed for each remaining cold/partial leaf
Return a short summary.
```

### Offline Dossier Compiler Brief (Split Paternal & Maternal)
```text
Compile <ROOT>/nodes/<paternal|maternal>-line.md using ONLY local files (<ROOT>/tree.json, tickets/, ledgers/, notes/). Do not run web searches.
Cover every ancestor in ascending order with:
- Full Name (& variants / patronymics / Latin forms)
- Status & Proof Level (proved / probable / possible / unresolved)
- Birth / Baptism Date & Place (keep bap. distinct from b.)
- Occupation & Major Life Events / Migrations
- Marriages (spouse, date, place, witnesses)
- Children (listed ONLY for household reconstruction; not traced forward)
- Death Date, Place & Cause (only if record-backed)
- Burial Place (cemetery, section/plot, stone ID)
- Parents (linked IDs)
- Layered Citations (access layer + archival layer; state index-only vs image-inspected; never cite internal notes/w*.md)
- Contradictions & Archival Errors Caught
- Warming Evidence Needed

Add Appendix A (Excluded Namesakes & Unverified Leads) and Appendix B (Cross-Report Discrepancies).
```

## 3. Visual Inspection & Media Hygiene

- **PDF-to-PNG recipe (Poppler `pdftoppm`):**
  ```sh
  pdftoppm -png -r 300 -f 1 -l 1 evidence/census/A14-1926-FormA.pdf /tmp/A14-page
  ```
  Read the rendered PNG visually to catch HTR/OCR hallucinations (misread counties, dropped birth townlands, swapped relationships, scribbled farm-succession notes in page margins).
- **Anti-HTML guard:** Some archives return a ~4 KB HTML error or Cloudflare page with HTTP 200 or disguised under a `.jpg`/`.pdf` filename. Always verify magic bytes (`scripts/audit_tree.py --root <ROOT>`) before archiving.
- **Blind second-opinion HTR:** For difficult 19th-century cursive registers, crop the line and strip filename/metadata hints before asking a second reader/model to transcribe independently, then reconcile differences.

## 4. Open-Source Exports & Companion Tooling (Verified MIT / Apache-2.0)

- **GEDCOM 7.0 export & validation:** [`DavidMStraub/python-gedcom7`](https://github.com/DavidMStraub/python-gedcom7) (`gedcom7`, MIT) validates against the official GEDCOM 7.0.18 ABNF grammar and bundles `evidence/` into portable `.gdz` (GEDZIP) archives. Legacy read-only 5.5.1 parsing: [`andy-z/ged4py`](https://github.com/andy-z/ged4py) (MIT).
- **Interactive pedigree visualisers:** Keep standalone zero-dependency offline HTML trees for fast sharing; for richer fan/hourglass/GEDCOM charts, consider [`donatso/family-chart`](https://github.com/donatso/family-chart) (MIT, D3/TS) or [`PeWu/topola`](https://github.com/PeWu/topola) (Apache-2.0).
- **Relational multi-branch scale-up:** If a project outgrows a single-proband folder into a permanent multi-branch database, pair Gramps Web with [`ianderso/gramps-evidence-mcp`](https://github.com/ianderso/gramps-evidence-mcp) (MIT, enforces citation-backed writes and living-person privacy).

## 5. Clean Distribution Checklist

Before sharing a folder or zip archive with family members or collaborators:
1. Reconcile all discrepancies flagged in Appendix B back into canonical tickets/dossiers.
2. Stage into a single top-level `<slug>/` folder (no zip-bombs): `README.md`, `genealogy.md`, `dossiers/`, `data/` (`tree.json`, `ancestors.csv`, optional `.ged`/`.gdz`), `records/` (only verified scans + `records/MANIFEST.md` with Notable Exclusions), and optional `tree.html`.
3. Exclude `.cache/`, `notes/`, `comms/`, `tickets/`, raw unverified downloads, duplicates, and disputed/false-lead images.
4. Run the automated integrity & privacy gate:
   ```sh
   python3 <SKILL_DIR>/scripts/audit_tree.py --root <stage>/<slug> --check-privacy --strict
   ```
5. Verify archive integrity with `unzip -tq <slug>-YYYY-MM-DD.zip`.
