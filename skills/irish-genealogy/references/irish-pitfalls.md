# Irish-Specific Genealogy Pitfalls & Matching Traps

Field-tested reference of matching traps, archival errors, and jurisdictional quirks that routinely trip up Irish genealogy research.

## 1. Given-Name Aliases, Diminutives & Latin Forms

Clerks wrote Latin or English in parish registers, phonetic English in civil registers, and informal pet names in censuses. Always expand queries across the full equivalence group:

| Canonical | Common Aliases & Interchangeable Forms | Latin (Catholic Registers) | Irish Origin / Local Note |
| :--- | :--- | :--- | :--- |
| **Sabina** | Sibby, Sibina, Sebina, Bina, Sally, *Beezie* (verify locally; also Bridget/Elizabeth) | Sabina, Sebena | *Sadhbh* / *Saidhbhín* (also rendered **Sarah**) |
| **Bridget / Brigid** | Biddy, Bridie, Bride, Breeda, Bedelia, **Delia**, Beesy, Bessy, Beezie | Brigida | *Bríd*; **Bridget <-> Delia** swap routinely in West of Ireland |
| **Catherine** | Kathleen, Kate, Katie, Kitty, Cassie, Cath | Catharina | *Caitlín* / *Caitríona* (**Kit/Kitty** can also be Christopher) |
| **Margaret** | Maggie, Peggy, Meg, Madge, Margery, Gretta | Margarita | *Mairéad* / *Maighréad* |
| **Honor / Honora** | Honoria, Hanora, Nora, Norah, Norry, Nonie, Onny, Hannah, Nancy | Honoria, Onoria | *Onóra*; often conflated with **Johanna** / **Anna** |
| **Jeremiah** | Jerry, Jeremy, Jerome, **Darby**, Dermot, Dermott | Jeremias, **Demetrius** | *Diarmaid* Latinised as *Demetrius* -> Jeremiah or Darby |
| **Gerard** | Gerry, Jerry, Garret, Garrett | Gerardus | Watch **Gerry <-> Jerry** spelling drift between family memory and records |
| **Patrick** | Pat, Paddy, Patsy, Packie, Padraig | Patricius | *Pádraig*; occasionally swapped with **Peter** in parts of Ulster |
| **Mary** | Maureen, Molly, Minnie, May, Mamie, Polly, Maria | Maria | *Máire*; watch compound forenames (`Mary Ann`, `Mary Kate`) |
| **Ellen / Eleanor** | Helen, Helena, Eileen, Nell, Nelly, Nora, Lena | Elena, Eleanora | *Eilín* / *Eibhlín* |
| **Winifred** | Winnie, Winny, **Una**, Oona, Oonagh, Unity, Onny | Wenefrida | *Úna*; **Winifred <-> Una** classic census-to-baptism switch |
| **Bartholomew** | Bartley, Bartle, Bat, Batty, Bart | Bartholomaeus | *Parthalán* |
| **Thaddeus** | Thady, Theady, Thade, **Timothy**, Tim, Timmy, Teague | Thaddeus, **Timotheus** | *Tadhg*; **Thaddeus <-> Timothy <-> Thady** swap routinely |
| **Henry** | Harry, Hal, Hendry | Henricus | Watch **Harry <-> Henry** across civil and parish entries |

- **Gender-ambiguous Irish names:** *Florence* (commonly male, *Fínghin* in Cork/Kerry), *Edie* (male, *Aodh*), *Giles* (female, *Síle*/Julia), *Evelyn* and *Sidney* (both sexes).
- **Single-forename indexing:** `irishgenealogy.ie` indexes only the **first** forename (`"John Patrick"` returns 0 hits; search `"John"`).

## 2. Traditional Naming Pattern & West-of-Ireland Patronymics

- **Traditional pattern (hypothesis generator only — never proof or disproof):**
  - Sons: 1st = paternal grandfather; 2nd = maternal grandfather; 3rd = father; 4th = father's eldest brother.
  - Daughters: 1st = maternal grandmother; 2nd = paternal grandmother; 3rd = mother; 4th = mother's eldest sister.
- **Necronyms:** Repeating a given name 1-4 years later in the same family almost always signals an earlier infant death, not two surviving siblings.
- **Patronymics / agnomens:** In single-surname rural townlands (Mayo, Galway, Donegal, Kerry, West Cork), returns frequently append a father's forename or trade in parentheses — e.g. `Anthony Staunton (Tom)` (directly pointing to father Thomas Staunton in Griffith's Valuation!) or Gaeltacht chain patronymics (`Seán Phóil Shéamuis`). Preserve the qualifier verbatim in a separate field and strip it only for database queries.

## 3. Age Drift, the 1908 Old Age Pension Jump & 1926 Understatement

- **Exact census nights:** 31 March 1901 · 2 April 1911 (true delta: 10 yrs 2 days) · 18 April 1926 (true delta from 1911: 15 yrs 16 days).
- **1908 Old Age Pension Act:** Paid up to 5s/week from Jan 1909 to age 70+ claimants. Because pre-1864 births had no civil certificate, adults inflated 1911 ages by **10-20+ years** over 1901 (real Erris examples: `55 -> 70`, `40 -> 66`, `50 -> 69`, `40 -> 70`!).
- **1926 age understatement & heaping:** Adults routinely shaved 5-11 years off their age or heaped ages on digits ending in `0` and `5` (real Erris example: a couple born 1888/1889 recorded as `30` and `25` in 1926 while 1901/1911 scans and headstones matched 1888/1889 to the exact year).
- **Death-certificate ages:** Secondary information reported by neighbours or clerks; routinely off by 5-15 years.
- **Rule:** Anchor on 1901 (no financial incentive to inflate), widen birth-year windows by `+/- 5` years (wider for 70+ in 1911), and check **1841/1851 Census Search Forms** for anyone born ~1821-1851 who lived past 1909.

## 4. Overlapping Jurisdictions & Border Villages

Ireland's 6 administrative layers do **not** nest cleanly:
`Townland` (master key) -> `Civil Parish` (Griffith's/Tithes/COI) | `Catholic Parish + Diocese` (NLI) | `DED` (1901/1911/1926 census) | `Poor Law Union = SRD` (civil BMDs; **crosses county lines**) | `Barony` -> `County`.

| Border Town / Village | Counties Straddled | SRDs / PLUs to Check |
| :--- | :--- | :--- |
| **Rooskey / Roosky** | Roscommon & Leitrim (near Longford) | **Strokestown** (Roosky RD) & **Mohill** (also check Longford) |
| **Athlone** | Westmeath & Roscommon | **Athlone** |
| **Ballinasloe** | Galway & Roscommon | **Ballinasloe** |
| **Carrick-on-Shannon** | Leitrim & Roscommon | **Carrick-on-Shannon** |
| **Drogheda** | Louth & Meath | **Drogheda** |

*(Also check Boyle [Roscommon/Mayo/Sligo], Ballinrobe [Mayo/Galway], Ardee [Louth/Meath], Dundalk [Louth/Armagh/Monaghan], Rathdown [Dublin/Wicklow], Lanesborough-Ballyleague [Longford/Roscommon], and duplicate townland names like the second Roosky in Castlemore parish, formerly Mayo.)*

## 5. Baptism vs Birth Dates & Late-Registration Fudging

- Civil registration began **1 April 1845** (non-Catholic marriages) and **1 January 1864** (all BMDs).
- Statutory deadlines tightened from 3 months (1863 Act) to **42 days** (1874/1880 Acts) with rising fines (up to 40s). Rural parents routinely **post-dated the civil birth** by weeks or months to dodge fines, so Catholic baptisms frequently precede civil birth dates.
- Early rural under-registration ran ~10-15% for births/marriages and up to ~30% for deaths. From 1878, check later quarters and back-of-volume **Late Registrations**.

## 6. Surname Fluidity & Prefix Drops

- `Ó` (`O'`) and `Mac` (`Mc`/`M'`) were widely dropped in the 17th-19th centuries and resumed unevenly during the Gaelic Revival. In early-20th-century Irish censuses, **~97.4%** of dual-spelling `Mc`/`Mac` surnames used `Mc` (it is *not* an Irish-vs-Scottish split).
- Always query bare stem + `O'` + `O` + `Mc` + `Mac` + phonetic variants (`Barrett/Barret`, `Reilly/O'Reilly/Riley`, `Deane/Dean`, `Staunton/Stanton`, `Gaughan/Gahan`, `McGowan/Smith`, `Coyne/Kyne`).
- Watch Irish-language feminine forms (`Ní`, `Nic`, `Bean Uí`, `Bean Mhic`) in Gaeltacht returns.

## 7. 1926 HTR Errors & Mandatory Visual Inspection

Automated handwriting recognition (HTR) in the 1926 Census JSON API produces systematic errors:
- **County hallucinations:** Handwritten `Co Mayo, Knocknalower` indexed as **`Carlow`**.
- **Dropped birth townlands:** The 1926 API birthplace filter captures county/country only and drops handwritten birth townlands (e.g. `Carrowmore`, `Derrynameel`, `Toorglass`) that are clearly legible on the Form A PDF!
- **Garbled free text & language:** `"Irish & English"` indexed as `"English Only"`, `"years_married": "146"`, `"children_born_alive": "Zen"`, garbled relationships, or missed marginal pencil notes showing farm succession from father to son.
- **Rule:** Download the Form A PDF (`scripts/nai_census.py fetch-pdf --render-png`) and read the handwritten image before accepting or rejecting any candidate.

## 8. The 1922 Four Courts Fire: Myth vs Reality

| Destroyed / Lost | Survived / Direct Substitute |
| :--- | :--- |
| Most **1821-1851 censuses** (30 June 1922 fire) | Surviving county fragments (`query_c19`) + **1841/1851 Old Age Pension Census Search Forms** |
| **1861 & 1871 censuses** (destroyed by state *pre-1922*) | **Griffith's Valuation (1847-1864)** & **Valuation Revision Books** |
| **1881 & 1891 censuses** (pulped in WWI *pre-1922*) | **Civil BMDs (1864+)**, church registers, Revision Books, Petty Sessions, Dog Licences |
| ~50%+ of **Church of Ireland** pre-1870 registers | Remaining ~half at RCBL, PRONI, or local parishes |
| Most **pre-1858 wills** & pre-1900 court files | **1901, 1911 & 1926 censuses**; **all civil BMDs (1845/1864+)**; **nearly all Catholic & Presbyterian registers**; **Tithe Applotment (1823-1837)**; **Registry of Deeds (1708+)**; **Virtual Record Treasury of Ireland** |

## 9. Indexing Gaps, Headstone Traps & Diaspora Marriages

- **Silent SRD indexing gaps:** Never interpret zero hits in one SRD as absence without a positive control (for example, Strokestown SRD returns 0 Reilly marriages for 1930-1950 while neighbouring Mohill returns 82 and Longford 119).
- **Missing Irish marriages may be in Britain:** Many mid-20th-century Irish couples met and married in England (e.g. Lincolnshire, London, Birmingham, Lancashire) during WWII/1940s-50s before returning to buy a farm in Ireland. Always check **FreeBMD** when a 1935-1955 Irish marriage is missing!
- **Shared-plot headstone suffixes:** Online cemetery indexes (e.g. `Bridget 1949 (Barrett)`) often abbreviate additional burials at the bottom of a shared family stone — do **not** read a parenthetical surname as a maiden name until you inspect the headstone photograph and civil marriage entry.
- **Search-snippet hallucinations:** Never adopt a maiden name from an automated search summary without opening the primary page; snippets routinely splice adjacent lines from unrelated county-forum posts.
