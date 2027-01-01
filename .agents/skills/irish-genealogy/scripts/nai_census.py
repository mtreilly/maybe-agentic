#!/usr/bin/env python3
"""Zero-dependency CLI for the open National Archives of Ireland (NAI) Census JSON APIs.

Supports 1821-1851 fragments (c19), 1901/1911 (all 32 counties), and 1926 (26 ROI counties),
plus surname prefix variant expansion, household reconstruction, verified Form A PDF download
(with magic-byte check against HTML error pages and optional 300-DPI PNG rendering via pdftoppm),
and Irish given-name / Latin alias lookup.

Respect NAI's Site Usage Policy: polite pacing, personal research, no bulk harvesting.

Usage:
  nai_census.py query --year 1926 --county Mayo --surname Reilly [--ded ...] [--townland ...] [--variants] [--group-households] [--json]
  nai_census.py fetch-pdf --year 1926 --image-group 408272 --out out.pdf [--render-png]
  nai_census.py fetch-pdf --year 1911 --nai-id nai002972142 --out out.pdf [--render-png]
  nai_census.py aliases Sabina Bridget Jeremiah
  nai_census.py --self-test
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_0111 = "https://api-census.nationalarchives.ie/census/query"
API_C19 = "https://api-census.nationalarchives.ie/census/query_c19"
API_0111_IMG = "https://api-census.nationalarchives.ie/census/image/{nai_id}.pdf"

API_1926 = "https://c26-api.nationalarchives.ie/api/census/query_c26a"
API_1926_REL = "https://c26-api.nationalarchives.ie/api/census/related_images"
API_1926_IMG = "https://c26-api.nationalarchives.ie/api/census/image_c26/{filename}"

USER_AGENT = "irish-genealogy-skill/1.0 (personal-research; polite-rate-limit)"
TIMEOUT_SECS = 30
MAX_PDF_BYTES = 50 * 1024 * 1024

GIVEN_NAME_GROUPS: dict[str, dict[str, list[str] | str]] = {
    "sabina": {"aliases": ["Sabina", "Sibby", "Sibina", "Sebina", "Bina", "Sarah", "Sally", "Beezie"], "latin": ["Sabina", "Sebena"], "note": "Sadhbh / Saidhbhin (Beezie can also be Bridget/Elizabeth)"},
    "bridget": {"aliases": ["Bridget", "Brigid", "Biddy", "Bridie", "Bride", "Bedelia", "Delia", "Beesy", "Beezie"], "latin": ["Brigida"], "note": "Bridget <-> Delia routine in West of Ireland"},
    "catherine": {"aliases": ["Catherine", "Kathleen", "Kate", "Katie", "Kitty", "Cassie", "Cath"], "latin": ["Catharina"], "note": "Caitlin / Caitriona"},
    "margaret": {"aliases": ["Margaret", "Maggie", "Peggy", "Meg", "Madge", "Margery", "Gretta"], "latin": ["Margarita"], "note": "Mairead"},
    "honor": {"aliases": ["Honor", "Honora", "Honoria", "Hanora", "Nora", "Norah", "Norry", "Nonie", "Onny", "Hannah", "Nancy"], "latin": ["Honoria", "Onoria"], "note": "Onora; sometimes conflated with Johanna/Anna"},
    "jeremiah": {"aliases": ["Jeremiah", "Jerry", "Jeremy", "Jerome", "Darby", "Derby", "Dermot"], "latin": ["Jeremias", "Demetrius"], "note": "Diarmaid Latinised as Demetrius"},
    "gerard": {"aliases": ["Gerard", "Gerry", "Jerry", "Garret", "Garrett"], "latin": ["Gerardus"], "note": "Gerry <-> Jerry spelling drift"},
    "patrick": {"aliases": ["Patrick", "Pat", "Paddy", "Patsy", "Packie", "Padraig"], "latin": ["Patricius"], "note": "Padraig; occasionally swapped with Peter in Ulster"},
    "mary": {"aliases": ["Mary", "Maureen", "Molly", "Minnie", "May", "Mamie", "Polly", "Maria"], "latin": ["Maria"], "note": "Maire; watch compound names (Mary Ann, Mary Kate)"},
    "ellen": {"aliases": ["Ellen", "Eleanor", "Helen", "Helena", "Eileen", "Nell", "Nelly", "Nora", "Lena"], "latin": ["Elena", "Eleanora"], "note": "Eilin / Eibhlin"},
    "winifred": {"aliases": ["Winifred", "Winnie", "Winny", "Una", "Oona", "Oonagh", "Unity", "Onny"], "latin": ["Wenefrida"], "note": "Una; Winifred <-> Una classic switch"},
    "bartholomew": {"aliases": ["Bartholomew", "Bartley", "Bartle", "Bat", "Batty", "Bart"], "latin": ["Bartholomaeus"], "note": "Parthalan"},
    "thaddeus": {"aliases": ["Thaddeus", "Thady", "Theady", "Thade", "Timothy", "Tim", "Timmy", "Teague"], "latin": ["Thaddeus", "Timotheus"], "note": "Tadhg; Thaddeus <-> Timothy <-> Thady"},
    "henry": {"aliases": ["Henry", "Harry", "Hal", "Hendry"], "latin": ["Henricus"], "note": "Harry <-> Henry common in Erris/Mayo"},
}


def expand_surname_variants(surname: str) -> list[str]:
    """Generate Irish O'/Mc/Mac/bare-stem surname variants without duplicates."""
    raw = surname.strip()
    if not raw:
        return []
    out: list[str] = []

    def add(v: str) -> None:
        if v and v not in out:
            out.append(v)

    add(raw)
    m_o = re.match(r"^O['’\s]?([A-Z][a-zA-Z]+)$", raw)
    m_mc = re.match(r"^(?:Mc|Mac|M['’])([A-Z][a-zA-Z]+)$", raw)
    if m_o:
        stem = m_o.group(1)
        add(f"O'{stem}")
        add(f"O{stem}")
        add(stem)
    elif m_mc:
        stem = m_mc.group(1)
        add(f"Mc{stem}")
        add(f"Mac{stem}")
        add(f"Mc {stem}")
        add(stem)
    else:
        add(f"O'{raw}")
        add(f"Mc{raw}")
        add(f"Mac{raw}")
    return out


def lookup_aliases(token: str) -> list[dict]:
    """Find matching Irish given-name equivalence groups for any alias or canonical name."""
    needle = token.strip().lower()
    hits = []
    for key, info in GIVEN_NAME_GROUPS.items():
        all_names = [key] + [a.lower() for a in info["aliases"]] + [l.lower() for l in info["latin"]]  # type: ignore[union-attr]
        if needle in all_names:
            hits.append({"canonical": key.title(), **info})
    return hits


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SECS) as resp:
        data = resp.read(20 * 1024 * 1024)
    return json.loads(data.decode("utf-8"))


def verify_pdf_bytes(data: bytes) -> None:
    """Fail loudly if downloaded bytes are empty or HTML instead of a real PDF."""
    if not data:
        raise ValueError("downloaded 0 bytes")
    head = data[:64]
    if re.match(rb"^\s*(?:<!doctype\s+html|<html\b|<head\b)", head, re.I):
        raise ValueError("received HTML block/error page instead of PDF")
    if not head.startswith(b"%PDF-"):
        raise ValueError(f"unexpected non-PDF magic bytes: {head[:16]!r}")


def query_nai(
    year: str,
    county: str | None,
    surname: str | None,
    firstname: str | None,
    ded: str | None,
    townland: str | None,
    limit: int,
    max_pages: int,
    variants: bool,
) -> list[dict]:
    surnames = expand_surname_variants(surname) if (surname and variants) else ([surname] if surname else [None])
    all_rows: list[dict] = []
    seen_keys: set[tuple] = set()

    for idx, sur in enumerate(surnames):
        if idx > 0:
            time.sleep(0.5)
        offset = 0
        for _page in range(max_pages):
            params: dict[str, str | int] = {"limit": limit, "offset": offset}
            if county:
                params["county"] = county
            if sur:
                params["surname"] = sur
            if ded:
                params["ded"] = ded
            if townland:
                params["townland"] = townland
            if year == "1926":
                base = API_1926
                if firstname:
                    params["first_name"] = firstname
            elif year == "c19":
                base = API_C19
                if firstname:
                    params["firstname"] = firstname
            else:
                base = API_0111
                params["census_year"] = year
                if firstname:
                    params["firstname"] = firstname

            url = f"{base}?{urllib.parse.urlencode(params)}"
            payload = http_get_json(url)
            rows = payload.get("results", [])
            for r in rows:
                row_key = (
                    r.get("id")
                    or r.get("person_id")
                    or (
                        r.get("census_year", year),
                        r.get("ded"),
                        r.get("townland"),
                        r.get("house_number") or r.get("aform_name"),
                        r.get("firstname") or r.get("first_name"),
                        r.get("surname"),
                        r.get("age") or r.get("updated_age"),
                    )
                )
                if row_key not in seen_keys:
                    seen_keys.add(row_key)
                    all_rows.append(r)
            offset += len(rows)
            if not rows or not payload.get("meta", {}).get("next"):
                break
            time.sleep(0.5)
    return all_rows


def group_households(rows: list[dict], year: str) -> dict[tuple[str, str, str, str], list[dict]]:
    grouped: dict[tuple[str, str, str, str], list[dict]] = collections.defaultdict(list)
    for r in rows:
        ded = str(r.get("ded") or "")
        townland = str(r.get("townland") or "")
        house = str(r.get("house_number") or r.get("aform_name") or "")
        img = str(r.get("image_group") or r.get("first_image") or "")
        if not img and isinstance(r.get("images"), list) and r["images"]:
            first = r["images"][0]
            if isinstance(first, dict):
                img = str(first.get("id") or first.get("filename") or "")
        grouped[(ded, townland, house, img)].append(r)
    return dict(sorted(grouped.items()))


def format_person(r: dict, year: str) -> str:
    fn = r.get("first_name") if year == "1926" else r.get("firstname")
    sn = r.get("surname") or ""
    age = r.get("updated_age") if year == "1926" else r.get("age")
    rel = r.get("updated_relationship_to_head") if year == "1926" else r.get("relation_to_head_updated")
    mar = r.get("updated_marriage") if year == "1926" else r.get("marriage_status")
    occ = r.get("categorised_personal_occupation") if year == "1926" else r.get("occupation")
    yrs = r.get("years_married") if year == "1926" else r.get("marriage_years")
    ch = r.get("children_born_alive") if year == "1926" else r.get("children_born")
    parts = [f"{fn or '?'} {sn}".strip(), f"age={age if age is not None else '?'}"]
    if rel:
        parts.append(str(rel))
    if mar:
        parts.append(str(mar))
    if occ:
        parts.append(f"occ={occ}")
    if yrs not in (None, "", "None"):
        parts.append(f"m_yrs={yrs}")
    if ch not in (None, "", "None"):
        parts.append(f"ch={ch}")
    return " | ".join(parts)


def pick_1926_pdf_name(rel_data: dict | list, form: str = "a") -> str:
    """Select the target Form A or Form B PDF filename from NAI 1926 related_images payload."""
    if isinstance(rel_data, dict):
        key = "bform_names" if form == "b" else "aform_names"
        names = rel_data.get(key) or []
        for item in names:
            if isinstance(item, str) and item.lower().endswith(".pdf"):
                return item
        candidates = rel_data.get("results", rel_data.get("images", []))
    else:
        candidates = rel_data
    for item in candidates:
        name = item if isinstance(item, str) else (item.get("filename") or item.get("image_name") or item.get("name"))
        if name and str(name).lower().endswith(".pdf"):
            return str(name)
    raise ValueError(f"no Form {form.upper()} PDF found in related_images response")


def fetch_pdf(year: str, out: Path, nai_id: str | None, image_group: str | None, render_png: bool, form: str = "a") -> list[Path]:
    if year == "1926":
        if not image_group:
            raise ValueError("--image-group is required for 1926 fetch-pdf")
        rel_url = f"{API_1926_REL}?{urllib.parse.urlencode({'image_group': image_group})}"
        rel_data = http_get_json(rel_url)
        filename = pick_1926_pdf_name(rel_data, form=form)
        pdf_url = API_1926_IMG.format(filename=urllib.parse.quote(filename))
    else:
        if not nai_id:
            raise ValueError("--nai-id is required for 1901/1911/c19 fetch-pdf")
        clean_id = re.sub(r"\.pdf$", "", nai_id.strip(), flags=re.I)
        pdf_url = API_0111_IMG.format(nai_id=urllib.parse.quote(clean_id))

    req = urllib.request.Request(pdf_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SECS) as resp:
        data = resp.read(MAX_PDF_BYTES + 1)
    if len(data) > MAX_PDF_BYTES:
        raise ValueError(f"PDF exceeds {MAX_PDF_BYTES} byte safety limit")
    verify_pdf_bytes(data)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    written = [out]

    if render_png:
        pdftoppm = shutil.which("pdftoppm")
        if not pdftoppm:
            raise RuntimeError("pdftoppm not found on PATH; cannot render PNG")
        prefix = out.with_suffix("")
        proc = subprocess.run(
            [pdftoppm, "-png", "-r", "300", str(out), str(prefix)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"pdftoppm failed ({proc.returncode}): {proc.stderr.strip()}")
        written.extend(sorted(out.parent.glob(f"{prefix.name}-*.png")))
    return written


def self_test() -> int:
    # 1. Surname variant expansion
    assert expand_surname_variants("O'Reilly") == ["O'Reilly", "OReilly", "Reilly"]
    assert expand_surname_variants("McIntyre") == ["McIntyre", "MacIntyre", "Mc Intyre", "Intyre"]
    assert "O'Connor" in expand_surname_variants("Connor")

    # 2. Alias lookup
    delia = lookup_aliases("Delia")
    assert delia and delia[0]["canonical"] == "Bridget"
    darby = lookup_aliases("Darby")
    assert darby and "Demetrius" in darby[0]["latin"]

    # 3. Household grouping
    sample = [
        {"ded": "Knocknalower", "townland": "Knocknalower", "aform_name": "H1", "image_group": "408272", "first_name": "Michael", "surname": "Deane", "updated_age": 30},
        {"ded": "Knocknalower", "townland": "Knocknalower", "aform_name": "H1", "image_group": "408272", "first_name": "Margaret", "surname": "Deane", "updated_age": 25},
    ]
    grouped = group_households(sample, "1926")
    assert len(grouped) == 1 and len(next(iter(grouped.values()))) == 2

    # 4. 1926 related_images schema selection
    rel_sample = {
        "aform_names": ["Knocknalower_2705_0011_0011_0_00021.pdf"],
        "bform_names": ["Knocknalower_2705_0011_0001_0_00001.pdf"],
    }
    assert pick_1926_pdf_name(rel_sample, "a") == "Knocknalower_2705_0011_0011_0_00021.pdf"
    assert pick_1926_pdf_name(rel_sample, "b") == "Knocknalower_2705_0011_0001_0_00001.pdf"

    # 5. PDF magic-byte guard rejects disguised HTML and accepts valid PDF
    verify_pdf_bytes(b"%PDF-1.7\n%ok\n")
    try:
        verify_pdf_bytes(b"<!DOCTYPE html><html>403 Forbidden</html>")
    except ValueError as exc:
        assert "HTML" in str(exc)
    else:
        raise AssertionError("expected HTML block page to fail verify_pdf_bytes")

    with tempfile.TemporaryDirectory() as _tmp:
        pass
    print("nai_census.py --self-test: OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Open NAI Irish Census API CLI (1821-1851, 1901, 1911, 1926).")
    parser.add_argument("--self-test", action="store_true", help="Run offline deterministic self-test")
    sub = parser.add_subparsers(dest="cmd")

    q = sub.add_parser("query", help="Query NAI Census JSON API")
    q.add_argument("--year", choices=("1901", "1911", "1926", "c19"), required=True)
    q.add_argument("--county")
    q.add_argument("--surname")
    q.add_argument("--firstname")
    q.add_argument("--ded")
    q.add_argument("--townland")
    q.add_argument("--variants", action="store_true", help="Expand O'/Mc/Mac/bare-stem surname variants")
    q.add_argument("--group-households", action="store_true", help="Group output by DED/townland/house")
    q.add_argument("--limit", type=int, default=200)
    q.add_argument("--max-pages", type=int, default=5)
    q.add_argument("--json", action="store_true", dest="as_json")

    fp = sub.add_parser("fetch-pdf", help="Download and verify a Form A PDF scan")
    fp.add_argument("--year", choices=("1901", "1911", "1926", "c19"), required=True)
    fp.add_argument("--nai-id", help="NAI image ID for 1901/1911/c19 (e.g. nai002972142)")
    fp.add_argument("--image-group", help="1926 image_group ID (e.g. 408272)")
    fp.add_argument("--form", choices=("a", "b"), default="a", help="1926 form type: a (Form A household) or b (Form B building)")
    fp.add_argument("--out", type=Path, required=True)
    fp.add_argument("--render-png", action="store_true", help="Also render 300-DPI PNG pages via pdftoppm")

    al = sub.add_parser("aliases", help="Look up Irish given-name aliases and Latin parish forms")
    al.add_argument("names", nargs="+")

    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()

    if args.cmd == "aliases":
        for tok in args.names:
            hits = lookup_aliases(tok)
            if not hits:
                print(f"{tok}: no built-in equivalence group")
            for h in hits:
                print(f"{tok} -> {h['canonical']}: aliases={', '.join(h['aliases'])} | latin={', '.join(h['latin'])} | {h['note']}")
        return 0

    if args.cmd == "query":
        rows = query_nai(
            year=args.year,
            county=args.county,
            surname=args.surname,
            firstname=args.firstname,
            ded=args.ded,
            townland=args.townland,
            limit=args.limit,
            max_pages=args.max_pages,
            variants=args.variants,
        )
        if args.as_json:
            print(json.dumps({"year": args.year, "count": len(rows), "results": rows}, indent=2))
            return 0
        print(f"NAI {args.year} census: {len(rows)} row(s)")
        if args.group_households:
            for (ded, townland, house, img), members in group_households(rows, args.year).items():
                print(f"\n[{ded} | {townland} | house={house} | ref={img}]")
                for m in members:
                    print("  -", format_person(m, args.year))
        else:
            for r in rows:
                print(f"- {r.get('ded')}/{r.get('townland')} | {format_person(r, args.year)}")
        return 0

    if args.cmd == "fetch-pdf":
        written = fetch_pdf(args.year, args.out, args.nai_id, args.image_group, args.render_png, form=args.form)
        for p in written:
            print(f"saved: {p}")
        return 0

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
