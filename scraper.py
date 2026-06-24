"""
HR Candidate Scraper — RARE Global Food
Uses Firecrawl Search API to find candidate profiles
on LinkedIn and Public Resumes — Metro Manila, Philippines.

Kalibrr was removed as a source: its candidate profiles are private/login-gated,
so search only ever surfaces public job postings (not people) from that domain.

Improvements over v1:
- Configurable max_results per query (default 5, range 3–10)
- Configurable delay between queries (default 1s)
- extra_locations parameter to broaden search beyond Metro Manila
- Richer skill keyword dictionary
- Better name/role parsing (handles more title formats)
- Falls back gracefully when Firecrawl returns 0 results
- Logs raw Firecrawl response shape for easier debugging
"""

import pandas as pd
import time
import re
from datetime import date
from firecrawl import FirecrawlApp
from config import FIRECRAWL_API_KEY

app = FirecrawlApp(api_key=FIRECRAWL_API_KEY)

# ── Default Metro Manila location terms ───────────────────────────────────────
DEFAULT_LOCATION_TERMS = [
    "Manila",
    "Makati",
    "BGC Taguig",
    "Quezon City",
    "Pasig",
    "Mandaluyong",
    "Ortigas",
]

SOURCE_DOMAINS = {
    "LinkedIn": "linkedin.com/in",
    "Resume":   "resume",
}

# ── Expanded skill keyword list ────────────────────────────────────────────────
SKILL_KEYWORDS = [
    # Tech
    "python", "java", "javascript", "typescript", "sql", "mysql", "postgresql",
    "excel", "powerpoint", "word", "google sheets", "google docs",
    "html", "css", "react", "node", "php", "django", "flask", "aws", "azure",
    # Business
    "leadership", "sales", "marketing", "communication", "management",
    "accounting", "finance", "hr", "recruitment", "logistics",
    "operations", "customer service", "project management", "data analysis",
    "negotiation", "business development", "supply chain", "procurement",
    "presentation", "teamwork", "problem solving", "analytical",
    "budget management", "forecasting", "kpi", "reporting",
    # Tools
    "adobe", "photoshop", "canva", "sap", "crm", "erp",
    "microsoft office", "google workspace", "hubspot", "salesforce",
    "quickbooks", "xero", "tableau", "power bi",
    # Food industry specific
    "food safety", "haccp", "quality control", "cold chain", "inventory",
    "warehouse", "distribution", "merchandising", "product development",
]


def _log(msg: str):
    print(f"[HR-SCRAPER] {msg}", flush=True)


def _clean(text: str) -> str:
    if not text:
        return ""
    return " ".join(str(text).strip().split())


def _firecrawl_search(query: str, max_results: int = 5) -> list:
    """Search using Firecrawl Search API. Returns normalised list of {url, title, snippet}."""
    results = []
    try:
        response = app.search(query, limit=max_results)

        # Normalise response — Firecrawl client may return dict or model object
        if isinstance(response, dict):
            items = (
                response.get("data")
                or response.get("results")
                or response.get("web")
                or []
            )
        else:
            items = (
                getattr(response, "data", None)
                or getattr(response, "results", None)
                or getattr(response, "web", None)
                or []
            )

        _log(f"  Firecrawl returned {len(items)} raw items")

        for item in items:
            if isinstance(item, dict):
                url     = item.get("url", "")
                title   = item.get("title", "") or (item.get("metadata") or {}).get("title", "")
                snippet = item.get("description", "") or (item.get("metadata") or {}).get("description", "")
            else:
                url = getattr(item, "url", "") or getattr(item, "link", "")
                title = getattr(item, "title", "")
                if not title:
                    meta = getattr(item, "metadata", None)
                    title = (
                        (getattr(meta, "title", "") if not isinstance(meta, dict) else meta.get("title", ""))
                        if meta else ""
                    )
                snippet = getattr(item, "description", "")
                if not snippet:
                    meta = getattr(item, "metadata", None)
                    snippet = (
                        (getattr(meta, "description", "") if not isinstance(meta, dict) else meta.get("description", ""))
                        if meta else ""
                    )

            if url and title:
                results.append({
                    "title":   _clean(title),
                    "url":     url,
                    "snippet": _clean(snippet),
                })

    except Exception as e:
        _log(f"  Firecrawl search error: {e}")

    return results


def _empty_record() -> dict:
    return {
        "full_name":        "",
        "role":             "",
        "profile_url":      "",
        "resume_url":       "",
        "skills":           [],
        "degree":           "",
        "degree_completed": False,
        "gpa_percentage":   "",
        "source_channel":   "",
        "round_number":     1,
        "location":         "Metro Manila, Philippines",
        "status":           "New",
        "date_found":       date.today().isoformat(),
        "raw_data":         {},
    }


def _parse_candidate(url: str, title: str, snippet: str, source: str, role: str) -> dict:
    """Extract name/role/location from Firecrawl result metadata."""
    rec = _empty_record()
    rec["source_channel"] = source
    rec["profile_url"]    = url
    rec["role"]           = role

    # Strip platform suffixes from title
    clean_title = re.sub(r'\|\s*(LinkedIn|Kalibrr|Resume|Jobstreet|Indeed).*$', '', title, flags=re.IGNORECASE).strip()
    clean_title = re.sub(r'-\s*Philippines.*$',  '', clean_title, flags=re.IGNORECASE).strip()
    clean_title = re.sub(r'-\s*Metro Manila.*$', '', clean_title, flags=re.IGNORECASE).strip()
    clean_title = re.sub(r'\s*\|\s*$',           '', clean_title).strip()

    # Split by dash / pipe / en-dash to extract name and role hint
    parts = re.split(r'\s[-|–|—]\s', clean_title)
    if parts:
        name = _clean(parts[0])
        # Reject obviously non-name strings
        bad_terms = ["search", "jobs", "find", "http", "www", "resume", "cv ", "profile", "candidates"]
        if len(name) > 2 and not any(x in name.lower() for x in bad_terms):
            # Capitalise properly
            rec["full_name"] = " ".join(w.capitalize() for w in name.split())
    if len(parts) >= 2:
        role_hint = _clean(parts[1])
        if role_hint:
            rec["role"] = role_hint

    rec["raw_data"] = {"title": title, "snippet": snippet, "url": url}
    _enrich_from_text(rec, f"{title} {snippet}")
    return rec


def _enrich_from_text(rec: dict, text: str):
    """Enrich record with skills, degree, and location parsed from free text."""
    t = text.lower()

    # Skills
    found = [s for s in SKILL_KEYWORDS if s in t]
    if found:
        rec["skills"] = list(dict.fromkeys(found))  # preserve order, remove dupes

    # Degree
    degree_map = {
        "bachelor of science": "Bachelor of Science",
        "bachelor of arts":    "Bachelor of Arts",
        "bachelor of business": "Bachelor of Business Administration",
        "bachelor":            "Bachelor's Degree",
        "bs ":                 "Bachelor of Science",
        "ba ":                 "Bachelor of Arts",
        "bba":                 "Bachelor of Business Administration",
        "master of business":  "MBA",
        "master":              "Master's Degree",
        "mba":                 "MBA",
        "phd":                 "PhD",
        "doctorate":           "PhD",
        "diploma":             "Diploma",
    }
    for key, label in degree_map.items():
        if key in t:
            rec["degree"]           = label
            rec["degree_completed"] = True
            break

    # Location — match most specific term first
    metro_terms = [
        ("bgc", "BGC, Taguig, Metro Manila, Philippines"),
        ("fort bonifacio", "BGC, Taguig, Metro Manila, Philippines"),
        ("makati", "Makati, Metro Manila, Philippines"),
        ("ortigas", "Ortigas, Pasig, Metro Manila, Philippines"),
        ("quezon city", "Quezon City, Metro Manila, Philippines"),
        ("pasig", "Pasig, Metro Manila, Philippines"),
        ("mandaluyong", "Mandaluyong, Metro Manila, Philippines"),
        ("alabang", "Alabang, Muntinlupa, Metro Manila, Philippines"),
        ("paranaque", "Parañaque, Metro Manila, Philippines"),
        ("las pinas", "Las Piñas, Metro Manila, Philippines"),
        ("marikina", "Marikina, Metro Manila, Philippines"),
        ("caloocan", "Caloocan, Metro Manila, Philippines"),
        ("san juan", "San Juan, Metro Manila, Philippines"),
        ("manila", "Manila, Metro Manila, Philippines"),
        ("metro manila", "Metro Manila, Philippines"),
        ("cebu", "Cebu City, Philippines"),
        ("davao", "Davao City, Philippines"),
    ]
    for term, label in metro_terms:
        if term in t:
            rec["location"] = label
            break


def scrape_candidates(
    role: str,
    sources: list = None,
    progress_bar=None,
    max_results: int = 5,
    delay: int = 1,
    extra_locations: list = None,
) -> pd.DataFrame:
    """
    Scrape candidates for `role` across `sources`.

    Parameters
    ----------
    role            : Job title / role string to search for.
    sources         : List of source names; defaults to all three.
    progress_bar    : Streamlit st.progress object (optional).
    max_results     : Max Firecrawl results per query (3–10).
    delay           : Seconds to sleep between queries (0–5).
    extra_locations : Extra city/area strings beyond the Metro Manila defaults.
    """
    if not sources:
        sources = ["LinkedIn", "Resume"]

    location_terms = DEFAULT_LOCATION_TERMS[:]
    if extra_locations:
        location_terms += [l for l in extra_locations if l not in location_terms]

    records      = []
    total_queries = len(sources) * len(location_terms)
    query_idx    = 0

    for source in sources:
        _log(f"Scraping {source} for role: {role}")

        for location in location_terms:
            query_idx += 1
            pct = int((query_idx / total_queries) * 88) + 5

            # Build platform-specific query string
            if source == "LinkedIn":
                query = f'site:linkedin.com/in "{role}" "{location}" Philippines'
            else:  # Public resumes
                # Try both PDF filetype and plain resume search for better coverage
                query = f'"{role}" "{location}" Philippines (resume OR CV) filetype:pdf'

            if progress_bar:
                progress_bar.progress(
                    pct,
                    text=f"Searching {source} — {location} [{query_idx}/{total_queries}]...",
                )

            _log(f"Query: {query}")
            results = _firecrawl_search(query, max_results=max_results)
            _log(f"  {len(results)} results for {source}/{location}")

            for item in results:
                url     = item["url"]
                title   = item["title"]
                snippet = item["snippet"]

                if not url or not title:
                    continue

                # URL validation per source
                if source == "LinkedIn" and "linkedin.com/in/" not in url.lower():
                    continue

                rec = _parse_candidate(url, title, snippet, source, role)

                if rec["full_name"] and len(rec["full_name"]) > 2:
                    records.append(rec)
                    _log(f"  Saved: {rec['full_name']} | {rec['role']} | {source} | {rec['location']}")

            if delay > 0:
                time.sleep(delay)

    if progress_bar:
        progress_bar.progress(98, text="Finalising results...")

    if not records:
        _log("No candidates found.")
        return pd.DataFrame()

    df = pd.DataFrame(records)
    df = df.drop_duplicates(subset=["profile_url"])
    df = df[df["full_name"].str.len() > 2]

    _log(f"Total unique candidates found: {len(df)}")
    return df
