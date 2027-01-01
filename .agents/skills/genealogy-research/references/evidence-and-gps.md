# Evidence Standards, GPS & Privacy Reference

Methodological rules adapted from the Genealogical Proof Standard (GPS), Elizabeth Shown Mills' *Evidence Explained* 3x3 matrix, CRAIGEN responsible-AI guidelines, and real-world multi-agent genealogy audits.

## 1. Genealogical Proof Standard (GPS) — Five Elements

Every claimed identity or parent-child link aiming for `proved` must satisfy all five elements:
1. **Reasonably exhaustive research:** All standard record classes for the time, place, and social group checked (not just one online index), including FAN associates (witnesses, sponsors, neighbours).
2. **Complete and accurate source citations:** Layered citations letting another researcher locate the exact image, register entry, or archival folio.
3. **Thorough analysis and correlation:** Independent evidence items weighed and correlated, not stacked as circular copies.
4. **Resolution of conflicting evidence:** Every date, age, name, or location conflict explicitly explained or flagged as unresolved.
5. **Soundly reasoned, coherently written conclusion:** A short proof summary showing how the evidence meets the bar without hand-waving.

## 2. The 3x3 Evidence Analysis Process Map

Evaluate each source-claim pair on **three independent axes**:

| Axis | Categories | Rule |
| :--- | :--- | :--- |
| **Source** (container form) | **Original** (first recording or faithful unaltered scan) · **Derivative** (index, transcript, abstract, OCR/HTR JSON) · **Authored** (family book, published genealogy, user tree, bio) | Never say "primary source" or "secondary source". |
| **Information** (informant knowledge) | **Primary** (eyewitness/participant at or near the event) · **Secondary** (hearsay, memory decades later) · **Indeterminate** (unknown informant) | One *Original* record mixes both: a civil death register image is *Original + Primary* for death date/place, but *Original + Secondary* for age and parents. |
| **Evidence** (relevance to question) | **Direct** (explicitly answers the question) · **Indirect** (requires combining/inferring) · **Negative** (meaningful absence of expected data) | Never say "primary evidence" or "secondary evidence". |

### Proof-Level Rubric (No Fake Decimal Scores)

| Proof Level | Criteria |
| :--- | :--- |
| **`proved`** | >= 2 independent `Original + Primary + Direct` records (or an airtight correlated indirect proof argument) with zero unresolved conflicts. |
| **`probable`** | Single uncorroborated `Original + Primary + Direct` record, corroborated `Original + Secondary + Direct` records, or strong indirect chain with minor explained drift (e.g. census age rounding). |
| **`possible`** | Single `Derivative` or `Authored` source, `Indeterminate` informant, unverified indirect clue, or index-only match awaiting image inspection. |
| **`unresolved`** | Irreconcilable conflict across records, or insufficient evidence to distinguish namesake candidates; always name the exact record required to resolve it. |

## 3. Layered Citation Format

For digitised or indexed records, always cite **both layers**: the digital access layer (portal, URL, database, image/record ID, access date) and the underlying archival layer (repository, collection, district/parish, volume, page, entry number).

- **Full Note:** `General Register Office (Ireland), Register of Marriages, Belmullet SRD, Co. Mayo, 20 Feb 1919, entry 14, Michael Gibbons and Annie Barrett (Group Reg ID 1826833SR); index entry accessed via IrishGenealogy.ie (https://irishgenealogy.ie/) on 2026-12-22 [Derivative index; original register image not yet inspected].`
- **Short Note:** `GRO Ireland, Belmullet Marriage Index, 20 Feb 1919, Gibbons-Barrett (1826833SR).`
- **Visual-Scan Note:** Always state explicitly whether you inspected the **index only** or the **original handwritten image**, and quote key fields verbatim.

## 4. Auditing Family Books, Memoirs & Online Trees

Family-compiled books, privately printed histories, Ancestry public trees, and Find a Grave user bios are invaluable lead mines — and notorious error multipliers. Apply this audit checklist before promoting any claim from an authored work:

1. **Collapse echo chambers to independence count = 1.** Five mentions across a 173-page family book (or ten Ancestry trees copying one GEDCOM) still equal one authored source until traced back to independent primary records.
2. **Never copy baptism dates as birth dates.** Family memoirs and parish-heavy compilations routinely list baptism dates under `b.`. Record them explicitly as `bap.` until a civil birth record establishes the birth date.
3. **Run biological and chronological sanity checks:**
   - Flag impossible sibling spacing (e.g. two full siblings born 6 months apart or out of sequence with census ages).
   - Flag marriages dated after a spouse's reported death or after children's baptisms without explanation.
   - Flag parent ages `< 15` or mother ages `> 50` at a child's birth.
   - Flag typos across pages (e.g. `1959` printed for a `1859` baptism, conflicting death years or spouse forenames on different pages).
4. **Separate sponsorship from parentage.** Being baptismal sponsors or marriage witnesses establishes a FAN relationship (kin, neighbours, or close associates), not proof of parentage.
5. **Preserve unverified leads outside the main tree.** Keep speculative earlier generations in an Appendix or `low_confidence` leaf with exact citations to verify (e.g. page numbers and referenced local publications).

## 5. Negative-Search Logging (`UNVERIFIED_ZERO` vs `NEGATIVE_EVIDENCE`)

Never infer that a person did not live, marry, or die in a place merely because a query returned zero hits.

- **`UNVERIFIED_ZERO`:** Default label for any empty search result.
- **`NEGATIVE_EVIDENCE`:** Upgrade only after passing all four checks:
  1. **Survival:** Confirmed the collection for that parish/district/year survived and is online.
  2. **Field coverage:** Verified the portal actually indexes the field you filtered on (for example, middle names omitted on `irishgenealogy.ie`, townland birthplaces omitted in 1926 census filters, pre-1900 mother's maiden name null).
  3. **Variant exhaustion:** Tried spelling variants, prefix drops, given-name aliases, widened age/year windows (`+/- 5` yrs), and neighbouring districts/counties.
  4. **Positive control:** Ran the *same* query pattern against a known neighbour, sibling, or contemporary entry in that exact district and year and confirmed a hit. (This catches silent indexing gaps such as Strokestown SRD returning zero 1930-1950 Reilly marriages while neighbouring Mohill/Longford return dozens.)

Append every negative search to `ledgers/negative-searches.jsonl`:

```json
{
  "search_id": "NS-2027-0001",
  "subject_id": "A-4",
  "question": "Did Martin Reilly marry Kathleen Barrett in Co. Roscommon 1935-1950?",
  "portal": "irishgenealogy.ie",
  "query_params": {"surnames": ["Reilly", "Barrett"], "years": "1935-1950", "region": "Roscommon SRDs"},
  "variants_tried": ["Reilly", "O'Reilly", "Riley", "Barrett", "Barret"],
  "positive_control": "Strokestown returned 0 Reilly marriages 1930-1950 vs 82 in Mohill -> district indexing gap",
  "classification": "UNVERIFIED_ZERO",
  "next_action": "Check England & Wales FreeBMD / post-1950 closure / family sources"
}
```

And append every ruled-out namesake to `ledgers/rejected-matches.jsonl` with the exact disqualifying evidence (spouse, sibling list, age, townland) so later waves never re-propose the same false match.

## 6. Living-Person Privacy & Responsible AI (CRAIGEN)

- **Default living cutoff:** Treat anyone born `< 110` years ago without a verified death record, burial, or obituary as `living`.
- **Minimal storage:** For living relatives in the active research workspace, record only name, relationship, and year/region strictly needed to anchor the tree. Never record SSNs/PPSNs, phone numbers, email addresses, medical records, or exact current street addresses.
- **Obituary / condolence-book restraint:** Public death notices (such as RIP.ie or local radio obits) are valid for verifying a deceased ancestor's death date, maiden name, townland, and predeceased relatives. Never bulk-scrape them, and never publish names, towns, or addresses of *living* survivors in exported trees or public repositories without explicit user consent.
- **Export redaction:** Strip internal agent paths, notes, and living-person details (`LIVING` placeholder or GEDCOM 7 `RESN CONFIDENTIAL`) before sharing deliverables externally.
