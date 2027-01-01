# Irish Genealogical Research Sources & APIs

Verified authoritative directory for Republic of Ireland, Northern Ireland, and Irish diaspora research (verified January 2027). Two major 2026 milestones underpin this workflow: the **1926 Census of Ireland** (26 counties) launched on 18 April 2026 with an open JSON API, and **1864-1870 civil death register images** were added to IrishGenealogy.ie on 8 December 2026.

## 1. Civil Registration (BMD)

| Source & URL | Access / Cost | Date Coverage | Agent-Usability Notes | Highest-Value Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **IrishGenealogy.ie** (`https://irishgenealogy.ie/`) | Free (no login; EUR 5 GRO research copy if image missing) | All 32 counties to 31 Dec 1921; 26 ROI counties from 1922. Open: Births >100 yrs (**1864-1925**), Marriages >75 yrs (**1845-1950**; non-RC from Apr 1845, RC from Jan 1864), Deaths >50 yrs (**1864-1975**, images complete). Refreshed annually (typically Q1). | **Cloudflare-protected (`curl` returns `403`).** Requires interactive browser session and Section 61 declaration. Never attempt to bypass CAPTCHAs/Turnstile. | Free original civil register PDFs (mother's maiden name, father's occupation, exact townland, marriage witnesses, death informant). |
| **GRONI / NIDirect** (`https://geni.nidirect.gov.uk` · `https://www.nidirect.gov.uk/services/go-groni-online`) | Free count search; GBP 0.50/credit (enhanced index + image views paid in credits) | 6 NI counties under 100/75/50 rule (incl. WWII deaths 1939-1954). Closed records onsite in Belfast only. | Login + credit balance + browser required; max 5-year range per search. | Post-1921 civil registrations in Antrim, Armagh, Down, Fermanagh, Derry/Londonderry, and Tyrone. |
| **FamilySearch Ireland Civil Registration Indexes** (`https://www.familysearch.org/`) | Free account | ~23M entries: all 32 counties to 1921 and ROI to **1958** (B/M/D). | Login-gated browser workflow. | Bridging **1926-1958 births** and **1951-1958 marriages** closed on IrishGenealogy.ie; retrieving SRD/Vol/Page refs to order GRO certs. |

### IrishGenealogy.ie Technical Quirks
- **SRD, not county:** Location filters use Superintendent Registrar's Districts (Poor Law Unions), which cross county lines. Searching "Cork" searches Cork SRD only.
- **First-name-only indexing:** Searching `"John Patrick"` returns zero hits; search `"John"` only.
- **Group Registration IDs (GRIDs):** Exist for all births, marriages since 1903, and deaths since 1924. Earlier records use `Year / Quarter / SRD / Volume / Page`. `N/R` means no scan is linked.
- **Known post-Feb-2025 redesign quirks:** Occasional `Not Found` PDF links, mis-indexed 1864 death dates, swapped neighbouring districts (e.g. Cashel / Carrick-on-Suir), `null` mother's maiden name on pre-1900 births, and silent district-level indexing gaps (always run a positive control).
- **Church records subset on IrishGenealogy.ie:** Free transcriptions (many imaged) only for **Dublin City, Cork & Ross, Kerry, and Carlow**.
- **GRO Roscommon Research Room** (`GROResearchRoom@welfare.ie`): Handles closed/present-day research copies (EUR 5 copy, EUR 20/day general search).

## 2. Censuses & Live Open NAI JSON APIs

No authentication required. Be a polite citizen: throttle requests (`~0.5s`), cache locally, set an honest `User-Agent`, and respect NAI's Site Usage Policy (personal research allowed; bulk scraping/republishing restricted).

| Census | Host & Endpoints | Coverage | Key API & Verification Notes |
| :--- | :--- | :--- | :--- |
| **1901 & 1911** | `https://api-census.nationalarchives.ie` · `GET /census/query`, `/census/facets`, `/census/image/{nai_id}.pdf` | ~8.83M rows (all 32 counties). | Embedded `images` array per row (`Form A`, `Form B1`, `Form B2`, `Form N`). PDF URL returns `307` to signed Object Storage (30-min TTL — cache API URL, not signed target). Legacy counties: `Queens` (Laois), `Kings` (Offaly), `Londonderry`. 1911 includes `marriage_years`, `children_born`, `children_living`. |
| **1926** | `https://c26-api.nationalarchives.ie` · `GET /api/census/query_c26a`, `/api/census/facets_c26a`, `/api/census/related_images?image_group=...`, `/api/census/image_c26/{filename}` | ~2.97M rows, 2,771 DEDs (**26 ROI counties only**; NI 1926 did not survive). | Use `GET` (not `HEAD`, which returns `405`). 3-step PDF flow: `query_c26a` -> `related_images` -> `image_c26/{filename}`. Prefer `updated_*` columns (`updated_age`, `updated_marriage`, `updated_irish_language`) over raw HTR. **Always inspect Form A PDF visually.** Also see `https://1926census.ie/`. |
| **1821-1851 fragments** | `https://api-census.nationalarchives.ie` · `GET /census/query_c19`, `/census/facets_c19`, `/census/image/{nai_id}.pdf` | ~497k rows (heaviest in Cavan, Londonderry, Antrim; 1861-1891: 0). | `age` is a string (`"about 50"`; check `age_in_mo`). 1821/1831 store religion as household counts on `hoh_flag=true` rows. Use `first_image`/`last_image` + `.pdf`. |

### Census Substitutes & Pre-1901 Records
- **Old Age Pension Census Search Forms (1841/1851):** `https://genealogy.nationalarchives.ie/` — free; recovers destroyed 1841/1851 households (even "no trace" forms list parents and townland).
- **Griffith's Valuation (1847-1864):** `https://griffiths.librariesireland.ie/` (`askaboutireland.ie/griffith-valuation/` redirects here) — free, all 32 counties with OS map overlays showing rateable occupiers, immediate lessors, and plot numbers.
- **Valuation Revision / Cancelled Land Books:** NI **1864-1933** free colour scans online at PRONI (`https://www.nidirect.gov.uk/information-and-services/search-archives-online/valuation-revision-books`); ROI 1850s-present at Tailte Eireann (`https://www.tailte.ie/valuation/archive-research/`, onsite Dublin). Coloured ink strikeouts pinpoint approximate death/inheritance years.
- **Tithe Applotment Books (1823-1837):** `https://titheapplotmentbooks.nationalarchives.ie/` (26 ROI counties indexed; NI parish books at PRONI eCatalogue `FIN/5/A`). Agricultural holdings >1 acre only (excludes towns).
- **Valuation Office House/Field/Tenure Books (1824-1856):** `https://genealogy.nationalarchives.ie/` — free underlying survey notes predating Griffith's.
- **1796 Flax Growers' List:** `https://www.failteromhat.com/flax/` — free static HTML (~60k names, strongest in Ulster).
- **Petty Sessions Court Registers (1828-1912)** & **Dog Licence Registers (1866-1920s, ~7.3M entries):** Findmypast (subscription) — locates landless/poor rural households year by year.

## 3. Church & Parish Registers

- **NLI Catholic Parish Registers (`https://registers.nli.ie/`):** Free, ~1740s-1880 (1,086 parishes; West/Mayo often start 1850s-1860s). **Unindexed microfilm images; raw `curl` returns `403` (use browser).** Search indexes on **Findmypast** (free index with account, direct links to NLI images) and **Ancestry** (`Ireland, Catholic Parish Registers, 1655-1915`), then always read the original NLI image + surrounding entries.
- **RootsIreland.ie (IFHF, `https://www.rootsireland.ie/`):** Subscription with view caps; bans bots. Strong for post-1880 RC transcripts, Protestant records, and county graveyards. **Major gaps:** no Cork City, West Cork, or Dublin City; check `https://rootsireland.ie/counties/` before subscribing.
- **Church of Ireland (RCBL):** `https://www.ireland.anglican.org/about/rcb-library/online-parish-records` — free survival lists identifying whether a parish survived 1922 and where it is held (RCBL, PRONI, or local custody).
- **Presbyterian (PRONI & PHS):** `https://www.nidirect.gov.uk/publications/proni-guide-church-records` — free PDF catalogues; digitised images onsite at PRONI. Note Presbyterian clergy marriages were legally restricted pre-1782 (check Church of Ireland registers too).

## 4. Land, Probate, Military & Institutional

- **Virtual Record Treasury of Ireland (`https://virtualtreasury.ie/`):** Free Beyond 2022 reconstructions of pre-1922 records (1766 Religious Census, Hearth Money Rolls, Armagh wills, census gleanings, 18th-c. deeds).
- **Registry of Deeds Index Project (`https://irishdeedsindex.net/`):** Free HTML index (1708-1929, ~650k+ volunteer name entries) linking to free-account FamilySearch memorial scans (`https://www.familysearch.org/search/catalog/185720`). Essential for 18th-c. marriage settlements and leases for lives.
- **NAI Calendars of Wills & Administrations (`https://willcalendars.nationalarchives.ie/`):** Free 1858-1920 linked images (PRONI NI 1858-1965 at `nidirect.gov.uk/services/search-will-calendars`; ROI 1922-1982 PDFs via NAI catalogue; Diocesan/Prerogative indexes 1596-1858).
- **Soldiers' Wills (`https://soldierswills.nationalarchives.ie/`):** Free 1914-1918 WWI Irish soldiers' next-of-kin scans.
- **Military Service Pensions Collection & BMH (`https://www.militaryarchives.ie/`):** Free 1913-1923 sworn statements, pension files (100-400 pp. PDFs; search women under both maiden and married names + Irish forms), and 1922 Army Census.
- **RIC (1816-1922) & DMP (1836-1925) Police Records:** Findmypast / Ancestry (reliable searchable indexes; UCD's DMP host has intermittent SSL/takedown issues). Records give native county, recommender, and wife's native county.
- **Landed Estates Database (`https://landedestates.ie/`):** Free Connacht/Munster/Ulster estate guide; Landed Estates Court Rentals (1850-1885) indexed on Findmypast.
- **Workhouse / Poor Law Records:** `https://www.workhouses.org.uk/records/` plus county library PDFs (e.g. `mayo.ie` Ballinrobe PLU books).

## 5. Geography, Mapping & Jurisdiction Tools

- **IreAtlas / SeanRuad (`https://thecore.com/seanruad/`):** Free 1851 Townlands Index mapping misspelled townlands -> Civil Parish, Barony, PLU, acreage. **Never visit `seanruad.com` (hijacked domain).**
- **John Grenham (`https://johngrenham.com/`):** Freemium (5 record-ref views/24h free). Best first stop to map Civil Parish <-> RC Parish <-> SRD/PLU and check every surviving register.
- **Townlands.ie (`https://www.townlands.ie/page/download/`):** Free bulk OSM GeoJSON/CSV/Shapefile downloads with `LOGAINM_RE` IDs (no live `/api/townlands/` endpoint).
- **Logainm.ie (`https://www.logainm.ie/` · API v1.1 `https://docs.gaois.ie/en/data/logainm/v1.1/api`):** Official Irish/English placename REST API (requires free Gaois API key).
- **SWilson (`https://www.swilson.info/`):** Free ITM coordinate finder for townlands, chapels, and coastguard stations.
- **GeoHive Historic Maps (`https://webapps.geohive.ie/mapviewer/index.html`) & PRONI Map Viewer (`https://www.nidirect.gov.uk/services/search-proni-historical-maps-viewer`):** Free OSI 1st Ed. 6-inch (1837-1842) and 25-inch (1888-1913) maps showing historic townland borders, cabins, chapels, and graveyards.

## 6. Newspapers, Obituaries, Graveyards & Local Portals

- **RIP.ie (`https://rip.ie/`):** Free to search/read (July 2006-present, all 32 counties; Jan 2025 fee applies only to funeral directors posting notices). Crucial for post-2006 deaths, maiden names, townlands, and condolence clues (never bulk-scrape or publish living survivors).
- **Irish Newspaper Archives (`https://www.irishnewsarchive.com/`) & British Newspaper Archive (`https://www.britishnewspaperarchive.com/`):** Subscriptions (free onsite in many Irish libraries/NLI). INA covers national/regional Irish papers (1738+); BNA excels for Ulster/NI and British-side diaspora obits.
- **Local Radio Obituaries:** Free WordPress HTML (e.g. MidWest Radio `https://midwestradio.ie/obituary-categories/death-notices/`, Highland Radio, Radio Kerry, Ocean FM) — captures rural West of Ireland & emigrant deaths.
- **County Library & Volunteer Portals:** `mayo.ie/en-ie/library`, `clarelibrary.ie/eolas/coclare/genealogy/genealog.htm`, `donegalculture.ie`, `igp-web.com/IGPArchives/` — static HTML/PDFs, highly reliable.
- **Graveyard Surveys:** `https://www.irishgraveyards.ie/` (free mapped surveys), `https://historicgraves.com/` (free GPS-mapped community surveys & transcripts), `https://billiongraves.com/`, `https://www.findagrave.com/` (`403` to raw `curl`; use browser and verify headstone photos), plus local county indexes (e.g. `goldenlangan.com` for Erris/Mayo).

## 7. Diaspora & Cross-Border (Britain & US)

- **FreeBMD (`https://www.freebmd.org.uk/`):** Free England & Wales civil BMD indexes (1837-1990s), plain CGI search.
- **GRO UK (`https://www.gro.gov.uk/gro/content/`):** Free account index search (Births 1837-1934, Deaths 1837-1957); uniquely exposes **mother's maiden name on pre-1911 births** and exact age at death pre-1866. PDFs GBP 3.
- **1939 Register (England & Wales):** Findmypast / Ancestry — taken 29 Sep 1939, gives exact birth dates and updated married surnames (fills 1921-1951 census gap).
- **ScotlandsPeople (`https://www.scotlandspeople.gov.uk/`):** Free index, GBP 1.50/image (6 credits). Statutory BMDs from 1855; **Scottish death certs name both parents including mother's maiden name**, and 1855 records state Irish parish/county of birth.
- **Ellis Island (`https://www.statueofliberty.org/ellis-island/`) & Steve Morse One-Step (`https://stevemorse.org/`, `403` to raw `curl`):** 1892-1924 manifests; post-1907 two-page manifests record last permanent residence (exact townland) and nearest relative in Ireland.
- **NARA Catalog & AAD (`https://www.archives.gov/research/catalog/help/api`, `https://aad.archives.gov/aad/`):** Free API + 1846-1851 NYC Famine-era passenger lists, naturalisations, and draft cards.

## 8. Companion Open-Source Tooling (Verified MIT / Apache-2.0)

- **`dmarkey/irish-census-mcp`** (MIT, `uvx irish-census-mcp`): FastMCP server wrapping NAI 1821-1851, 1901/1911, 1926 APIs and `irishgenealogy.ie` queries with per-host concurrency caps.
- **`ItIsCuthNotCup/genealogy-agent-skills`** (Apache-2.0): Zero-dependency Python CLIs including `irish_all32_cli.py` (HistoricGraves live search, UK Gazette Ireland notices, Logainm Wikidata lookups) and `paleography_dates_cli.py` (`blind-htr-prep`).
