---
name: irish-genealogy
description: Research Republic of Ireland, Northern Ireland, and Irish diaspora ancestry using open NAI 1821-1926 census JSON APIs, civil BMD rules (100/75/50), parish/land/probate archives, 6-level Irish jurisdiction mapping, and Irish-specific matching safeguards.
---

# Irish Genealogy

All-Ireland (32-county + British/US diaspora) genealogical research playbook, verified for the post-April 2026 landscape (open 1926 Census JSON API + complete 1864-1975 ROI civil death register images).

Read the deeper guides when needed:
- [Irish Archives & APIs](references/irish-archives.md): verified URLs, open NAI JSON endpoints, civil BMD closure rules, parish registers, Griffith's/Tithe/Revision Books, Registry of Deeds, Virtual Record Treasury, Military Archives, RIP.ie, graveyards, and British/US diaspora sources.
- [Irish Pitfalls & Matching Traps](references/irish-pitfalls.md): given-name & Latin equivalence tables, naming patterns & patronymics, 1908 Old Age Pension & 1926 age drift, border-village jurisdictions, baptism-vs-birth fudging, `O'`/`Mc`/`Mac` fluidity, 1926 HTR errors, and 1922 Four Courts survival realities.
- Open NAI Census CLI: `scripts/nai_census.py` (query 1821-1851, 1901, 1911, and 1926 APIs, expand surname variants, group households, fetch & verify Form A PDFs, and look up Irish given-name aliases).

## Non-Negotiable Irish Rules

1. **Resolve the 6-level jurisdiction tuple before searching.** Map every place to `(townland, ded, civil_parish, catholic_parish, srd_plu, county)` via `thecore.com/seanruad/` (never `seanruad.com`), `johngrenham.com`, `townlands.ie`, or `logainm.ie`. Poor Law Unions / Superintendent Registrar's Districts (SRDs) and Catholic parishes routinely cross county lines (e.g. Rooskey spans Roscommon/Leitrim across Strokestown and Mohill SRDs).
2. **Hit the open NAI JSON APIs first, then inspect the original Form A PDF.** Query `api-census.nationalarchives.ie` (1901/1911/1821-1851) and `c26-api.nationalarchives.ie` (1926 ROI) via `scripts/nai_census.py`. Never trust 1926 HTR JSON alone: HTR drops birth townlands, misreads counties (e.g. `Carlow` for `Knocknalower`), and mangles free text. Download the Form A PDF, render at 300 DPI (`--render-png`), and read it visually.
3. **Never filter out a match on given-name or surname-prefix spelling alone.** Expand Irish given names against Latin parish forms and diminutives (`Sabina/Sibby/Beezie/Sarah`, `Bridget/Delia/Biddy`, `Catherine/Kathleen/Kate`, `Jeremiah/Darby/Demetrius`, `Thaddeus/Timothy/Thady`, `Winifred/Una`) and expand `O'`/`Mc`/`Mac`/bare-stem variants. On `irishgenealogy.ie`, search only the **first** forename (middle names return zero hits).
4. **Expect age jumps and age understatement.** Between 1901 and 1911, adults approaching 70 routinely inflated ages by 10-20 years for the 1908 Old Age Pension; 1926 adults often understated or heaped ages on `0`/`5`. Anchor on 1901 and widen birth-year windows by `+/- 5` years (wider for 70+ in 1911).
5. **Respect 100 / 75 / 50 civil closure rules and test for indexing gaps.** On `irishgenealogy.ie` (ROI / pre-1922 all-Ireland) and GRONI (post-1921 NI), births open at >100 yrs, marriages at >75 yrs, deaths at >50 yrs. `irishgenealogy.ie` is Cloudflare-protected (raw `curl` returns `403`; use a browser session, never bypass CAPTCHAs). Before treating zero hits as absence, run a positive control on a known neighbour/surname to detect silent SRD indexing gaps (e.g. Strokestown 1930-1950).
6. **Keep baptism dates separate from civil birth dates.** Post-1864 parents frequently post-dated civil births by weeks or months to dodge late-registration fines, so a Catholic baptism can precede the civil birth date. Never copy a baptism date from a parish register or family book as `b.`.
7. **Never stop at "burned in 1922."** All civil BMDs (1845/1864+), 1901/1911/1926 censuses, nearly all Catholic parish registers, Griffith's Valuation, Valuation Revision Books, Tithe Applotment Books, Registry of Deeds (1708+), and the Virtual Record Treasury of Ireland survived or have direct substitutes. Check specific parish/collection survival before declaring a record lost.
8. **Use RIP.ie and headstone photos responsibly.** RIP.ie (post-July 2006) and local radio obituaries are goldmines for deceased ancestors' townlands, maiden names, and predeceased kin — never bulk-scrape them or publish living survivors' details. Always verify headstone inscriptions on the photo itself (shared Irish family plots often append related surnames at the bottom of the stone).

## Recommended Six-Step Research Order

1. **Destination first (if diaspora):** Pull exact Irish townland/parish from Ellis Island/Steve Morse two-page manifests (post-1907), ScotlandsPeople (1855 records and death certs naming both parents), or FreeBMD + GRO UK (mother's maiden name pre-1911).
2. **Geography & parish mapping:** Resolve the 6-level tuple and check register survival on `johngrenham.com` + `thecore.com/seanruad/`.
3. **Open NAI Census sweep (1926 -> 1911 -> 1901 -> 1821-1851):** Reconstruct households, check 1911 `marriage_years` / `children_born` / `children_living`, and visually inspect every Form A PDF.
4. **Civil BMD PDFs:** Pull original register scans on `irishgenealogy.ie` (ROI/pre-1922) or GRONI (post-1921 NI); bridge 1926-1958 ROI births and 1951-1958 marriages via FamilySearch Ireland Civil Registration Indexes (1845-1958) to get SRD/Vol/Page for GRO orders.
5. **Pre-1864 & land/probate/military:** Cross-check `griffiths.librariesireland.ie` -> Valuation Revision Books (PRONI online for NI; Tailte Eireann onsite for ROI) -> `titheapplotmentbooks.nationalarchives.ie` -> Findmypast/Ancestry RC indexes verified on `registers.nli.ie` -> `irishdeedsindex.net` -> `willcalendars.nationalarchives.ie` / `virtualtreasury.ie` / `militaryarchives.ie`.
6. **Modern & graveyard triangulation:** Check `rip.ie`, county local radio obituaries, `irishgraveyards.ie`, `historicgraves.com`, county library portals, and Find a Grave (verify photos).

## Quick CLI Commands (`scripts/nai_census.py`)

```sh
# Query 1926 census with automatic O'/Mc/Mac/bare-stem expansion and household grouping
python3 <SKILL_DIR>/scripts/nai_census.py query --year 1926 --county Mayo --surname Reilly --ded "Belmullet" --variants --group-households

# Query 1901 or 1911 census by townland
python3 <SKILL_DIR>/scripts/nai_census.py query --year 1911 --county Mayo --townland Knocknalower --surname Deane --group-households

# Download a verified Form A PDF (1901/1911 by nai_id, or 1926 by image_group) and render 300-DPI PNG for visual read
python3 <SKILL_DIR>/scripts/nai_census.py fetch-pdf --year 1926 --image-group 408272 --out evidence/census/A14-1926-FormA.pdf --render-png

# Expand Irish given-name & Latin equivalents
python3 <SKILL_DIR>/scripts/nai_census.py aliases Sabina Bridget Jeremiah Thaddeus

# Offline self-test (proves variant expansion, grouping, and fake-HTML rejection)
python3 <SKILL_DIR>/scripts/nai_census.py --self-test
```
