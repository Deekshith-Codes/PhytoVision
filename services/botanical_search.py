"""
PhytoVision — Global Plant Explorer Service
Free public botanical search engine integrating GBIF, iNaturalist, Wikipedia,
and verified Kew POWO external reference links.
No paid APIs, API keys, or LLM calls are used.
"""
from __future__ import annotations

import re
import time
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

import httpx
import streamlit as st

from model_utils import format_species_name, get_plant_info, load_class_names

_HEADERS = {"User-Agent": "PhytoVision-Botanical-Explorer/1.0 (academic-open-botany)"}
_GBIF_BASE = "https://api.gbif.org/v1"
_INAT_BASE = "https://api.inaturalist.org/v1"
_WIKI_REST_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary"
_WIKI_API = "https://en.wikipedia.org/w/api.php"

_DEFAULT_TIMEOUT = 8.0
_MIN_PROVIDER_INTERVAL_SEC = 0.25
_LAST_PROVIDER_CALL: Dict[str, float] = {}

_DISALLOWED_LICENSES = {"", "none", "all-rights-reserved", "copyright", "unknown"}

CURATED_SUGGESTIONS: List[Tuple[str, str]] = [
    ("Ocimum tenuiflorum", "Tulsi / Holy Basil"),
    ("Hibiscus rosa-sinensis", "Shoe Flower"),
    ("Aloe vera", "Medicinal Succulent"),
    ("Rosa damascena", "Damask Rose"),
    ("Ficus religiosa", "Sacred Fig / Peepal"),
    ("Nelumbo nucifera", "Sacred Lotus"),
    ("Curcuma longa", "Turmeric"),
    ("Moringa oleifera", "Drumstick Tree"),
]


def _respect_rate_limit(provider: str) -> None:
    """Apply a gentle per-provider spacing on uncached HTTP calls."""
    now = time.monotonic()
    prev = _LAST_PROVIDER_CALL.get(provider, 0.0)
    elapsed = now - prev
    if elapsed < _MIN_PROVIDER_INTERVAL_SEC:
        time.sleep(_MIN_PROVIDER_INTERVAL_SEC - elapsed)
    _LAST_PROVIDER_CALL[provider] = time.monotonic()


def _http_get_json(
    url: str,
    *,
    provider: str,
    params: Optional[Dict[str, Any]] = None,
    timeout: float = _DEFAULT_TIMEOUT,
    follow_redirects: bool = False,
) -> Tuple[Optional[Dict[str, Any] | List[Any]], Optional[str]]:
    """Perform a safe GET request returning (json_payload, error_message)."""
    _respect_rate_limit(provider)
    try:
        resp = httpx.get(
            url,
            params=params,
            headers=_HEADERS,
            timeout=timeout,
            follow_redirects=follow_redirects,
        )
        if resp.status_code == 429:
            return None, f"{provider} rate limit reached (HTTP 429). Please wait a moment and retry."
        if resp.status_code == 404:
            return None, None
        if resp.status_code != 200:
            return None, f"{provider} returned HTTP {resp.status_code}."
        return resp.json(), None
    except httpx.TimeoutException:
        return None, f"{provider} request timed out."
    except httpx.HTTPError:
        return None, f"Could not reach {provider} API (network unavailable)."
    except ValueError:
        return None, f"{provider} returned invalid JSON."


def is_in_classifier_dataset(query: str) -> tuple[bool, str | None]:
    """Check whether the queried plant matches one of the 17 classifier species."""
    q = (query or "").strip()
    if not q:
        return False, None
    local = get_plant_info(q)
    if local:
        return True, local.get("common_name")
    for cls_name in load_class_names():
        fmt = format_species_name(cls_name)
        if fmt.lower() == q.lower() or cls_name.lower() == q.lower():
            return True, fmt
    return False, None


def _normalize_taxon_name(name: str) -> str:
    """Normalize a scientific name for strict taxonomic identity comparison."""
    cleaned = re.sub(r"\s+", " ", (name or "").strip().lower())
    return cleaned


def _is_clear_license(license_code: Optional[str]) -> bool:
    """Allow displaying images only when a clear open license code is provided."""
    code = (license_code or "").strip().lower()
    if code in _DISALLOWED_LICENSES:
        return False
    return code.startswith("cc") or code in {"pd", "public-domain", "public domain", "gfdl"}


def _clean_html_text(raw: str) -> str:
    """Strip basic HTML tags from GBIF description snippets safely."""
    no_tags = re.sub(r"<[^>]+>", " ", raw or "")
    return re.sub(r"\s+", " ", no_tags).strip()


def _validate_query(query: str) -> Tuple[str, Optional[str]]:
    """Validate and sanitize a plant search query."""
    q = re.sub(r"\s+", " ", (query or "").strip())
    if not q:
        return "", "Please enter a common name, scientific name, synonym, or plant family."
    if len(q) < 2:
        return q, "Please enter at least 2 characters to search global botanical records."
    if not re.search(r"[A-Za-z\u00C0-\u024F]", q):
        return q, "Please enter a valid plant name using alphabetical characters."
    return q, None


def _has_whole_word(query_norm: str, text: str) -> bool:
    """Return True if query_norm (or simple plural) appears as a whole word in text."""
    if not query_norm or not text:
        return False
    t_norm = _normalize_taxon_name(text)
    variants = [query_norm]
    if not query_norm.endswith("s"):
        variants.append(query_norm + "s")
    for var in variants:
        if re.search(rf"(?<![a-z0-9]){re.escape(var)}(?![a-z0-9])", t_norm):
            return True
    return False


def _is_exact_common_name(query_norm: str, common_names: List[str]) -> bool:
    """Return True when query matches a common name exactly (including singular/plural)."""
    if not query_norm:
        return False
    accepted_forms = {query_norm, f"{query_norm}s"} if not query_norm.endswith("s") else {query_norm, query_norm[:-1]}
    return any(_normalize_taxon_name(c) in accepted_forms for c in common_names if c)


def _classify_match_type(
    query: str,
    accepted_name: str,
    matched_name: str,
    taxonomic_status: str,
    common_names: List[str],
    family: str,
    rank: str = "SPECIES",
    gbif_match_type: Optional[str] = None,
) -> str:
    """Distinguish exact, common-name, genus/species, family, close, synonym, and approximate matches."""
    q_norm = _normalize_taxon_name(query)
    acc_norm = _normalize_taxon_name(accepted_name)
    mat_norm = _normalize_taxon_name(matched_name)
    fam_norm = _normalize_taxon_name(family)
    rank_upper = (rank or "").upper()
    status_upper = (taxonomic_status or "").upper()

    if gbif_match_type == "FUZZY":
        return "Approximate Match"
    if q_norm and q_norm == acc_norm:
        if rank_upper == "FAMILY":
            return "Family Match"
        return "Exact Match"
    if _is_exact_common_name(q_norm, common_names) or any(_has_whole_word(q_norm, c) for c in common_names):
        return "Common Name Match"
    if (
        q_norm
        and rank_upper in {"GENUS", "SPECIES", "SUBSPECIES", "VARIETY"}
        and acc_norm.startswith(q_norm + " ")
    ):
        return "Genus / Species Match"
    if fam_norm and q_norm == fam_norm:
        return "Family Match"
    if q_norm and _has_whole_word(q_norm, acc_norm):
        return "Close Match"
    if "SYNONYM" in status_upper and (
        (mat_norm and (q_norm == mat_norm or mat_norm.startswith(q_norm + " ") or _has_whole_word(q_norm, mat_norm)))
    ):
        return "Synonym Match"
    return "Approximate Match"


@st.cache_data(ttl=3600, show_spinner=False)
def _resolve_gbif_accepted_canonical(accepted_key: int, timeout: float = _DEFAULT_TIMEOUT) -> Optional[str]:
    """Fetch the authoritative GBIF canonicalName for an accepted taxon key."""
    payload, _ = _http_get_json(f"{_GBIF_BASE}/species/{accepted_key}", provider="GBIF", timeout=timeout)
    if isinstance(payload, dict):
        canon = (payload.get("canonicalName") or "").strip()
        if canon:
            return canon
    return None


def _fetch_gbif_search_uncached(
    query: str,
    rank: str,
    page: int,
    page_size: int,
    timeout: float,
) -> Tuple[List[Dict[str, Any]], int, Optional[str]]:
    """Fetch GBIF Plantae taxa for a given query, rank, and page."""
    offset = max(0, (page - 1) * page_size)
    params: Dict[str, Any] = {
        "q": query,
        "highertaxonKey": 6,  # Plantae
        "limit": page_size,
        "offset": offset,
    }
    if rank and rank.upper() != "ALL":
        params["rank"] = rank.upper()

    payload, err = _http_get_json(f"{_GBIF_BASE}/species/search", provider="GBIF", params=params, timeout=timeout)
    if err and payload is None:
        return [], 0, err
    if not isinstance(payload, dict):
        return [], 0, None

    # Also query /species/match on page 1 to catch exact or spelling-variation fuzzy matches
    fuzzy_match_type: Optional[str] = None
    matched_usage_key: Optional[int] = None
    if page == 1:
        match_payload, _ = _http_get_json(
            f"{_GBIF_BASE}/species/match",
            provider="GBIF",
            params={"name": query, "kingdom": "Plantae", "verbose": "false"},
            timeout=timeout,
        )
        if isinstance(match_payload, dict) and match_payload.get("matchType") in {"EXACT", "FUZZY"}:
            fuzzy_match_type = match_payload.get("matchType")
            matched_usage_key = match_payload.get("usageKey")

    items = payload.get("results", []) or []
    total_count = int(payload.get("count", len(items)) or 0)
    records: List[Dict[str, Any]] = []
    seen_keys: set[Tuple[str, str]] = set()

    for item in items:
        if not isinstance(item, dict):
            continue
        usage_key = item.get("key")
        accepted_key = item.get("acceptedKey") or usage_key
        raw_matched = (item.get("canonicalName") or item.get("scientificName") or "").strip()
        raw_accepted = (item.get("accepted") or raw_matched).strip()
        item_rank = (item.get("rank") or "UNKNOWN").upper()
        tax_status = (item.get("taxonomicStatus") or "UNKNOWN").upper()

        if "SYNONYM" not in tax_status and item.get("canonicalName"):
            accepted_canonical = item["canonicalName"].strip()
        elif "SYNONYM" in tax_status and accepted_key and accepted_key != usage_key:
            resolved_canon = _resolve_gbif_accepted_canonical(int(accepted_key), timeout=timeout)
            if resolved_canon:
                accepted_canonical = resolved_canon
            elif item_rank == "SPECIES" and item.get("species") and raw_accepted.lower().startswith(item["species"].lower()):
                accepted_canonical = item["species"].strip()
            else:
                accepted_canonical = raw_accepted or raw_matched
        else:
            accepted_canonical = raw_accepted or raw_matched

        if not accepted_canonical:
            continue

        dedup_id = (str(accepted_key or _normalize_taxon_name(accepted_canonical)), item_rank)
        if dedup_id in seen_keys:
            continue
        seen_keys.add(dedup_id)

        vernaculars: List[str] = []
        for v in item.get("vernacularNames") or []:
            if isinstance(v, dict) and v.get("vernacularName"):
                vname = v["vernacularName"].strip()
                if vname and vname.lower() not in {x.lower() for x in vernaculars}:
                    vernaculars.append(vname)
            if len(vernaculars) >= 4:
                break

        descs = [
            _clean_html_text(d.get("description", ""))
            for d in (item.get("descriptions") or [])
            if isinstance(d, dict) and d.get("description")
        ]
        short_desc = next((d for d in descs if len(d) > 20), "")
        if len(short_desc) > 220:
            short_desc = short_desc[:217].rstrip() + "..."

        family = item.get("family") or "Information unavailable"
        order = item.get("order") or "Information unavailable"
        match_type = _classify_match_type(
            query=query,
            accepted_name=accepted_canonical,
            matched_name=raw_matched,
            taxonomic_status=tax_status,
            common_names=vernaculars,
            family=family,
            rank=item_rank,
            gbif_match_type=fuzzy_match_type if usage_key == matched_usage_key else None,
        )

        records.append(
            {
                "id": f"gbif:{accepted_key or usage_key}",
                "gbif_key": accepted_key or usage_key,
                "inat_id": None,
                "accepted_scientific_name": accepted_canonical,
                "matched_name": raw_matched,
                "authorship": (item.get("authorship") or "").strip(),
                "common_names": vernaculars,
                "common_name": vernaculars[0] if vernaculars else "Information unavailable",
                "family": family,
                "order": order,
                "genus": item.get("genus") or "Information unavailable",
                "rank": item_rank.title(),
                "taxonomic_status": tax_status.replace("_", " ").title(),
                "match_type": match_type,
                "short_description": short_desc or "Information unavailable",
                "photo_url": None,
                "photo_source": None,
                "photo_license": None,
                "photo_attribution": None,
                "sources": ["GBIF"],
                "gbif_url": f"https://www.gbif.org/species/{accepted_key or usage_key}"
                if (accepted_key or usage_key)
                else f"https://www.gbif.org/species/search?q={quote(accepted_canonical)}",
                "inat_url": None,
                "wiki_url": None,
                "kew_url": f"https://powo.science.kew.org/results?q={quote(accepted_canonical)}",
            }
        )

    return records, total_count, None


def _fetch_inat_search_uncached(
    query: str,
    rank: str,
    page: int,
    page_size: int,
    timeout: float,
) -> Tuple[List[Dict[str, Any]], int, Optional[str]]:
    """Fetch iNaturalist Plantae taxa (taxon_id=47126) with license-verified photos."""
    params: Dict[str, Any] = {
        "q": query,
        "taxon_id": 47126,  # Plantae
        "per_page": page_size,
        "page": page,
        "locale": "en",
    }
    if rank and rank.upper() != "ALL":
        params["rank"] = rank.lower()

    payload, err = _http_get_json(f"{_INAT_BASE}/taxa", provider="iNaturalist", params=params, timeout=timeout)
    if err and payload is None:
        return [], 0, err
    if not isinstance(payload, dict):
        return [], 0, None

    items = payload.get("results", []) or []
    total_count = int(payload.get("total_results", len(items)) or 0)
    records: List[Dict[str, Any]] = []

    for item in items:
        if not isinstance(item, dict):
            continue
        taxon_id = item.get("id")
        sci_name = (item.get("name") or "").strip()
        if not sci_name:
            continue
        item_rank = (item.get("rank") or "unknown").title()
        pref_common = (item.get("preferred_common_name") or "").strip()
        common_names = [pref_common] if pref_common else []

        # Strictly verify photo license before exposing image URL
        default_photo = item.get("default_photo") or {}
        photo_url = None
        photo_license = None
        photo_attr = None
        if isinstance(default_photo, dict):
            lic = default_photo.get("license_code")
            if _is_clear_license(lic):
                photo_url = default_photo.get("medium_url") or default_photo.get("url")
                photo_license = str(lic).upper()
                photo_attr = default_photo.get("attribution") or "iNaturalist contributor"

        wiki_summary_raw = _clean_html_text(item.get("wikipedia_summary") or "")
        short_desc = wiki_summary_raw[:217].rstrip() + "..." if len(wiki_summary_raw) > 220 else wiki_summary_raw

        match_type = _classify_match_type(
            query=query,
            accepted_name=sci_name,
            matched_name=sci_name,
            taxonomic_status="ACCEPTED",
            common_names=common_names,
            family="",
            rank=item_rank,
        )

        records.append(
            {
                "id": f"inat:{taxon_id}",
                "gbif_key": None,
                "inat_id": taxon_id,
                "accepted_scientific_name": sci_name,
                "matched_name": sci_name,
                "authorship": "",
                "common_names": common_names,
                "common_name": pref_common or "Information unavailable",
                "family": "Information unavailable",
                "order": "Information unavailable",
                "genus": sci_name.split()[0] if " " in sci_name else "Information unavailable",
                "rank": item_rank,
                "taxonomic_status": "Accepted",
                "match_type": match_type,
                "short_description": short_desc or "Information unavailable",
                "photo_url": photo_url,
                "photo_source": "iNaturalist" if photo_url else None,
                "photo_license": photo_license,
                "photo_attribution": photo_attr,
                "observations_count": item.get("observations_count"),
                "sources": ["iNaturalist"],
                "gbif_url": None,
                "inat_url": f"https://www.inaturalist.org/taxa/{taxon_id}" if taxon_id else None,
                "wiki_url": item.get("wikipedia_url"),
                "kew_url": f"https://powo.science.kew.org/results?q={quote(sci_name)}",
            }
        )

    return records, total_count, None


def _fetch_wikipedia_summary_uncached(target_title: str, timeout: float) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Fetch Wikipedia REST summary; omit image unless MediaWiki confirms an open license."""
    clean_title = (target_title or "").strip()
    if not clean_title:
        return None, None

    payload, err = _http_get_json(
        f"{_WIKI_REST_SUMMARY}/{quote(clean_title.replace(' ', '_'))}",
        provider="Wikipedia",
        timeout=timeout,
        follow_redirects=True,
    )
    if err and payload is None:
        return None, err

    # Fallback to opensearch if exact title was not found
    if not isinstance(payload, dict) or payload.get("type") == "disambiguation" or not payload.get("extract"):
        search_payload, search_err = _http_get_json(
            _WIKI_API,
            provider="Wikipedia",
            params={"action": "opensearch", "search": clean_title, "limit": 3, "format": "json"},
            timeout=timeout,
        )
        if search_err and search_payload is None:
            return None, search_err
        if isinstance(search_payload, list) and len(search_payload) >= 2 and search_payload[1]:
            best_title = str(search_payload[1][0])
            payload, err2 = _http_get_json(
                f"{_WIKI_REST_SUMMARY}/{quote(best_title.replace(' ', '_'))}",
                provider="Wikipedia",
                timeout=timeout,
                follow_redirects=True,
            )
            if err2 and payload is None:
                return None, err2
        else:
            return None, None

    if not isinstance(payload, dict) or payload.get("type") == "disambiguation" or not payload.get("extract"):
        return None, None

    page_title = payload.get("title", clean_title)
    # Verify image license via MediaWiki extmetadata before exposing thumbnail
    thumb_url = None
    thumb_license = None
    thumb_attr = None
    if (payload.get("thumbnail") or {}).get("source"):
        img_meta, _ = _http_get_json(
            _WIKI_API,
            provider="Wikipedia",
            params={
                "action": "query",
                "titles": page_title,
                "prop": "pageimages|imageinfo",
                "piprop": "thumbnail|name",
                "pithumbsize": 500,
                "generator": "images",
                "gimlimit": 1,
                "iiprop": "extmetadata",
                "format": "json",
            },
            timeout=timeout,
        )
        # Only attach Wikipedia thumbnail if clear open license is verified
        if isinstance(img_meta, dict):
            pages = (img_meta.get("query") or {}).get("pages") or {}
            for p_obj in pages.values():
                for ii in p_obj.get("imageinfo") or []:
                    ext = ii.get("extmetadata") or {}
                    lic_short = ((ext.get("LicenseShortName") or {}).get("value") or "").strip()
                    artist = _clean_html_text((ext.get("Artist") or {}).get("value") or "")
                    if _is_clear_license(lic_short):
                        thumb_url = (payload.get("thumbnail") or {}).get("source")
                        thumb_license = lic_short
                        thumb_attr = artist or "Wikimedia Commons contributor"
                        break
                if thumb_url:
                    break

    return {
        "title": page_title,
        "extract": payload.get("extract", ""),
        "description": payload.get("description", ""),
        "url": (payload.get("content_urls") or {}).get("desktop", {}).get("page"),
        "thumbnail": thumb_url,
        "thumbnail_license": thumb_license,
        "thumbnail_attribution": thumb_attr,
        "source": "Wikipedia",
    }, None


def _merge_taxon_records(
    gbif_records: List[Dict[str, Any]],
    inat_records: List[Dict[str, Any]],
    wiki_summary: Optional[Dict[str, Any]],
    query: str = "",
) -> List[Dict[str, Any]]:
    """
    Merge GBIF and iNaturalist taxa ONLY when both accepted canonical scientific name
    and taxonomic rank match strictly. Never merge distinct species with similar names.
    """
    merged: List[Dict[str, Any]] = []
    index_by_identity: Dict[Tuple[str, str], int] = {}

    for rec in gbif_records:
        ident = (_normalize_taxon_name(rec["accepted_scientific_name"]), rec["rank"].lower())
        if ident not in index_by_identity:
            index_by_identity[ident] = len(merged)
            merged.append(dict(rec))

    for irec in inat_records:
        ident = (_normalize_taxon_name(irec["accepted_scientific_name"]), irec["rank"].lower())
        if ident in index_by_identity:
            existing = merged[index_by_identity[ident]]
            if "iNaturalist" not in existing["sources"]:
                existing["sources"].append("iNaturalist")
            existing["inat_id"] = irec["inat_id"]
            existing["inat_url"] = irec["inat_url"]
            existing["observations_count"] = irec.get("observations_count")
            if "accepted" in (irec.get("taxonomic_status") or "").lower():
                existing["taxonomic_status"] = "Accepted"
            if not existing.get("wiki_url") and irec.get("wiki_url"):
                existing["wiki_url"] = irec["wiki_url"]
            if existing.get("common_name") in (None, "", "Information unavailable") and irec.get("common_name") != "Information unavailable":
                existing["common_name"] = irec["common_name"]
            for cn in irec.get("common_names") or []:
                if cn.lower() not in {x.lower() for x in existing["common_names"]}:
                    existing["common_names"].append(cn)
            if not existing.get("photo_url") and irec.get("photo_url"):
                existing["photo_url"] = irec["photo_url"]
                existing["photo_source"] = irec["photo_source"]
                existing["photo_license"] = irec["photo_license"]
                existing["photo_attribution"] = irec["photo_attribution"]
            if existing.get("short_description") == "Information unavailable" and irec.get("short_description") != "Information unavailable":
                existing["short_description"] = irec["short_description"]
            if query:
                existing["match_type"] = _classify_match_type(
                    query=query,
                    accepted_name=existing["accepted_scientific_name"],
                    matched_name=existing.get("matched_name", existing["accepted_scientific_name"]),
                    taxonomic_status=existing["taxonomic_status"],
                    common_names=existing.get("common_names") or [],
                    family=existing.get("family", ""),
                    rank=existing.get("rank", "SPECIES"),
                )
        else:
            index_by_identity[ident] = len(merged)
            merged.append(dict(irec))

    # Attach Wikipedia extract/badge ONLY to exact/accepted matching taxon
    if wiki_summary:
        w_title_norm = _normalize_taxon_name(wiki_summary.get("title", ""))
        for rec in merged:
            acc_norm = _normalize_taxon_name(rec["accepted_scientific_name"])
            if acc_norm and (acc_norm == w_title_norm or acc_norm in w_title_norm):
                if "Wikipedia" not in rec["sources"]:
                    rec["sources"].append("Wikipedia")
                if not rec.get("wiki_url") and wiki_summary.get("url"):
                    rec["wiki_url"] = wiki_summary["url"]
                if rec.get("short_description") == "Information unavailable" and wiki_summary.get("extract"):
                    ext = wiki_summary["extract"]
                    rec["short_description"] = ext[:217].rstrip() + "..." if len(ext) > 220 else ext
                if not rec.get("photo_url") and wiki_summary.get("thumbnail"):
                    rec["photo_url"] = wiki_summary["thumbnail"]
                    rec["photo_source"] = "Wikipedia / Wikimedia Commons"
                    rec["photo_license"] = wiki_summary.get("thumbnail_license")
                    rec["photo_attribution"] = wiki_summary.get("thumbnail_attribution")

    q_norm = _normalize_taxon_name(query)
    match_priority = {
        "Exact Match": 0,
        "Common Name Match": 1,
        "Genus / Species Match": 2,
        "Family Match": 3,
        "Close Match": 4,
        "Synonym Match": 5,
        "Approximate Match": 6,
    }
    merged.sort(
        key=lambda r: (
            match_priority.get(r["match_type"], 9),
            0 if _is_exact_common_name(q_norm, r.get("common_names") or []) else 1,
            0 if "accepted" in (r.get("taxonomic_status") or "").lower() else 1,
            0 if "GBIF" in r["sources"] and "iNaturalist" in r["sources"] else 1,
            -(int(r.get("observations_count") or 0)),
            0 if r.get("photo_url") else 1,
        )
    )
    return merged


@st.cache_data(ttl=1800, show_spinner=False)
def suggest_plant_names(query: str, limit: int = 6, timeout: float = 5.0) -> List[str]:
    """Return cached search suggestions from GBIF & local/curated names when query >= 3 chars."""
    q = re.sub(r"\s+", " ", (query or "").strip())
    if len(q) < 3:
        return [sci for sci, _ in CURATED_SUGGESTIONS[:limit]]

    suggestions: List[str] = []
    seen: set[str] = set()
    payload, _ = _http_get_json(
        f"{_GBIF_BASE}/species/suggest",
        provider="GBIF",
        params={"q": q, "highertaxonKey": 6, "limit": limit},
        timeout=timeout,
    )
    if isinstance(payload, list):
        for item in payload:
            if isinstance(item, dict):
                name = (item.get("canonicalName") or item.get("scientificName") or "").strip()
                if name and name.lower() not in seen:
                    seen.add(name.lower())
                    suggestions.append(name)
    return suggestions[:limit]


def _explore_global_plants_uncached(
    query: str,
    *,
    rank: str = "ALL",
    source_filter: str = "ALL",
    match_filter: str = "ALL",
    page: int = 1,
    page_size: int = 8,
    timeout: float = _DEFAULT_TIMEOUT,
) -> Dict[str, Any]:
    """Core uncached Global Plant Explorer pipeline (callable directly in tests)."""
    q, validation_err = _validate_query(query)
    if validation_err:
        return {
            "success": False,
            "query": q,
            "in_classifier": False,
            "classifier_species": None,
            "results": [],
            "wiki_summary": None,
            "page": page,
            "page_size": page_size,
            "has_more": False,
            "total_estimate": 0,
            "weak_matches_only": False,
            "provider_warnings": [],
            "kew_search_url": f"https://powo.science.kew.org/results?q={quote(q)}" if q else "https://powo.science.kew.org/",
            "gbif_search_url": f"https://www.gbif.org/species/search?q={quote(q)}" if q else "https://www.gbif.org/species/search",
            "error": validation_err,
        }

    in_clf, clf_name = is_in_classifier_dataset(q)
    encoded_q = quote(q)
    kew_search_url = f"https://powo.science.kew.org/results?q={encoded_q}"
    gbif_search_url = f"https://www.gbif.org/species/search?q={encoded_q}"

    provider_warnings: List[str] = []
    gbif_records: List[Dict[str, Any]] = []
    inat_records: List[Dict[str, Any]] = []
    gbif_total = 0
    inat_total = 0

    src_upper = (source_filter or "ALL").upper()
    if src_upper in {"ALL", "GBIF"}:
        gbif_records, gbif_total, gbif_err = _fetch_gbif_search_uncached(q, rank, page, page_size, timeout)
        if gbif_err:
            provider_warnings.append(gbif_err)

    if src_upper in {"ALL", "INATURALIST"}:
        inat_records, inat_total, inat_err = _fetch_inat_search_uncached(q, rank, page, page_size, timeout)
        if inat_err:
            provider_warnings.append(inat_err)

    wiki_target = (
        inat_records[0]["accepted_scientific_name"]
        if inat_records
        else (gbif_records[0]["accepted_scientific_name"] if gbif_records else q)
    )
    wiki_summary, wiki_err = _fetch_wikipedia_summary_uncached(wiki_target, timeout)
    if wiki_err:
        provider_warnings.append(wiki_err)

    merged = _merge_taxon_records(gbif_records, inat_records, wiki_summary, query=q)

    if (match_filter or "ALL").upper() == "EXACT":
        exact_types = {
            "Exact Match",
            "Common Name Match",
            "Genus / Species Match",
            "Family Match",
            "Close Match",
            "Synonym Match",
        }
        merged = [r for r in merged if r["match_type"] in exact_types]

    weak_matches_only = bool(merged) and all(r["match_type"] == "Approximate Match" for r in merged)
    has_more = (page * page_size) < max(gbif_total, inat_total)
    total_estimate = max(gbif_total, inat_total, len(merged))

    if not merged and not wiki_summary and provider_warnings:
        return {
            "success": False,
            "query": q,
            "in_classifier": in_clf,
            "classifier_species": clf_name,
            "results": [],
            "wiki_summary": None,
            "page": page,
            "page_size": page_size,
            "has_more": False,
            "total_estimate": 0,
            "weak_matches_only": False,
            "provider_warnings": provider_warnings,
            "kew_search_url": kew_search_url,
            "gbif_search_url": gbif_search_url,
            "error": " · ".join(provider_warnings),
        }

    return {
        "success": True,
        "query": q,
        "in_classifier": in_clf,
        "classifier_species": clf_name,
        "results": merged,
        "wiki_summary": wiki_summary,
        "page": page,
        "page_size": page_size,
        "has_more": has_more,
        "total_estimate": total_estimate,
        "weak_matches_only": weak_matches_only,
        "results": merged,
        "wiki_summary": wiki_summary,
        "page": page,
        "page_size": page_size,
        "has_more": has_more,
        "total_estimate": total_estimate,
        "provider_warnings": provider_warnings,
        "kew_search_url": kew_search_url,
        "gbif_search_url": gbif_search_url,
        "error": None if (merged or wiki_summary) else f"No matching botanical records found for '{q}'.",
    }


@st.cache_data(ttl=1800, show_spinner=False)
def explore_global_plants(
    query: str,
    rank: str = "ALL",
    source_filter: str = "ALL",
    match_filter: str = "ALL",
    page: int = 1,
    page_size: int = 8,
    timeout: float = _DEFAULT_TIMEOUT,
) -> Dict[str, Any]:
    """Cached Global Plant Explorer search across GBIF, iNaturalist, and Wikipedia."""
    return _explore_global_plants_uncached(
        query,
        rank=rank,
        source_filter=source_filter,
        match_filter=match_filter,
        page=page,
        page_size=page_size,
        timeout=timeout,
    )


def _get_plant_explorer_details_uncached(
    accepted_scientific_name: str,
    gbif_key: Optional[int] = None,
    inat_id: Optional[int] = None,
    timeout: float = _DEFAULT_TIMEOUT,
) -> Dict[str, Any]:
    """Fetch lazy botanical details (taxonomy, synonyms, distributions, observations) for one taxon."""
    sci = (accepted_scientific_name or "").strip()
    details: Dict[str, Any] = {
        "accepted_scientific_name": sci or "Information unavailable",
        "taxonomy": {
            "Kingdom": "Information unavailable",
            "Phylum": "Information unavailable",
            "Class": "Information unavailable",
            "Order": "Information unavailable",
            "Family": "Information unavailable",
            "Genus": "Information unavailable",
            "Species": sci or "Information unavailable",
            "Taxonomic Status": "Information unavailable",
        },
        "common_names": [],
        "synonyms": [],
        "description": "Information unavailable",
        "morphology": "Information unavailable",
        "distribution": [],
        "habitat": "Information unavailable",
        "observations": [],
        "references": {
            "kew_powo_url": f"https://powo.science.kew.org/results?q={quote(sci)}" if sci else None,
            "gbif_url": f"https://www.gbif.org/species/{gbif_key}" if gbif_key else None,
            "inat_url": f"https://www.inaturalist.org/taxa/{inat_id}" if inat_id else None,
            "wikipedia_url": None,
        },
        "provider_warnings": [],
    }

    # 1. GBIF detail endpoints
    if gbif_key:
        sp_data, sp_err = _http_get_json(f"{_GBIF_BASE}/species/{gbif_key}", provider="GBIF", timeout=timeout)
        if sp_err:
            details["provider_warnings"].append(sp_err)
        elif isinstance(sp_data, dict):
            details["taxonomy"] = {
                "Kingdom": sp_data.get("kingdom") or "Information unavailable",
                "Phylum": sp_data.get("phylum") or "Information unavailable",
                "Class": sp_data.get("class") or "Information unavailable",
                "Order": sp_data.get("order") or "Information unavailable",
                "Family": sp_data.get("family") or "Information unavailable",
                "Genus": sp_data.get("genus") or "Information unavailable",
                "Species": sp_data.get("canonicalName") or sp_data.get("species") or sci or "Information unavailable",
                "Taxonomic Status": (sp_data.get("taxonomicStatus") or "Information unavailable").replace("_", " ").title(),
            }

        vern_data, _ = _http_get_json(
            f"{_GBIF_BASE}/species/{gbif_key}/vernacularNames",
            provider="GBIF",
            params={"limit": 12},
            timeout=timeout,
        )
        if isinstance(vern_data, dict):
            cns: List[str] = []
            for v in vern_data.get("results") or []:
                vn = (v.get("vernacularName") or "").strip() if isinstance(v, dict) else ""
                if vn and vn.lower() not in {x.lower() for x in cns}:
                    cns.append(vn)
            details["common_names"] = cns[:10]

        syn_data, _ = _http_get_json(
            f"{_GBIF_BASE}/species/{gbif_key}/synonyms",
            provider="GBIF",
            params={"limit": 10},
            timeout=timeout,
        )
        if isinstance(syn_data, dict):
            syns: List[str] = []
            for s in syn_data.get("results") or []:
                sn = (s.get("canonicalName") or s.get("scientificName") or "").strip() if isinstance(s, dict) else ""
                if sn and sn.lower() != sci.lower() and sn.lower() not in {x.lower() for x in syns}:
                    syns.append(sn)
            details["synonyms"] = syns[:8]

        dist_data, _ = _http_get_json(
            f"{_GBIF_BASE}/species/{gbif_key}/distributions",
            provider="GBIF",
            params={"limit": 20},
            timeout=timeout,
        )
        if isinstance(dist_data, dict):
            locs: List[str] = []
            for d in dist_data.get("results") or []:
                if not isinstance(d, dict):
                    continue
                area = (d.get("locality") or d.get("country") or d.get("locationId") or "").strip()
                est = (d.get("establishmentMeans") or "").strip()
                label = f"{area} ({est.title()})" if area and est else area
                if label and label not in locs:
                    locs.append(label)
            details["distribution"] = locs[:12]

        desc_data, _ = _http_get_json(
            f"{_GBIF_BASE}/species/{gbif_key}/descriptions",
            provider="GBIF",
            params={"limit": 10},
            timeout=timeout,
        )
        if isinstance(desc_data, dict):
            for d in desc_data.get("results") or []:
                if not isinstance(d, dict):
                    continue
                dtype = (d.get("type") or "").lower()
                text = _clean_html_text(d.get("description") or "")
                if not text:
                    continue
                if "morph" in dtype or "diagnos" in dtype:
                    if details["morphology"] == "Information unavailable":
                        details["morphology"] = text
                elif "hab" in dtype or "ecol" in dtype:
                    if details["habitat"] == "Information unavailable":
                        details["habitat"] = text
                elif details["description"] == "Information unavailable":
                    details["description"] = text

    # 2. Wikipedia overview
    wiki_sum, wiki_err = _fetch_wikipedia_summary_uncached(sci, timeout)
    if wiki_err:
        details["provider_warnings"].append(wiki_err)
    elif wiki_sum:
        details["references"]["wikipedia_url"] = wiki_sum.get("url")
        if details["description"] == "Information unavailable" and wiki_sum.get("extract"):
            details["description"] = wiki_sum["extract"]

    # 3. iNaturalist taxon + research-grade observations (with clear photo licenses only)
    resolved_inat_id = inat_id
    if not resolved_inat_id and sci:
        inat_lookup, inat_err = _http_get_json(
            f"{_INAT_BASE}/taxa",
            provider="iNaturalist",
            params={"q": sci, "taxon_id": 47126, "per_page": 3},
            timeout=timeout,
        )
        if inat_err:
            details["provider_warnings"].append(inat_err)
        elif isinstance(inat_lookup, dict):
            for candidate in inat_lookup.get("results") or []:
                if isinstance(candidate, dict) and _normalize_taxon_name(candidate.get("name", "")) == _normalize_taxon_name(sci):
                    resolved_inat_id = candidate.get("id")
                    details["references"]["inat_url"] = f"https://www.inaturalist.org/taxa/{resolved_inat_id}"
                    break

    if resolved_inat_id:
        obs_data, obs_err = _http_get_json(
            f"{_INAT_BASE}/observations",
            provider="iNaturalist",
            params={
                "taxon_id": resolved_inat_id,
                "photos": "true",
                "quality_grade": "research",
                "per_page": 6,
                "order_by": "votes",
            },
            timeout=timeout,
        )
        if obs_err:
            details["provider_warnings"].append(obs_err)
        elif isinstance(obs_data, dict):
            obs_places: List[str] = []
            for obs in obs_data.get("results") or []:
                if not isinstance(obs, dict):
                    continue
                place = (obs.get("place_guess") or "").strip()
                if place and place not in obs_places:
                    obs_places.append(place)
                photos = obs.get("photos") or []
                for ph in photos:
                    if not isinstance(ph, dict):
                        continue
                    lic = ph.get("license_code")
                    if not _is_clear_license(lic):
                        continue
                    url = (ph.get("url") or "").replace("square.", "medium.")
                    if not url:
                        continue
                    user_info = obs.get("user") or {}
                    observer = (user_info.get("name") or user_info.get("login") or "iNaturalist observer").strip()
                    details["observations"].append(
                        {
                            "photo_url": url,
                            "license": str(lic).upper(),
                            "attribution": ph.get("attribution") or observer,
                            "observer": observer,
                            "place": place or "Location unavailable",
                            "observed_on": obs.get("observed_on_string") or "Date unavailable",
                            "observation_url": obs.get("uri") or f"https://www.inaturalist.org/observations/{obs.get('id')}",
                            "source": "iNaturalist",
                        }
                    )
                    break  # max 1 licensed photo per observation
            if not details["distribution"] and obs_places:
                details["distribution"] = [f"{p} (iNaturalist observation)" for p in obs_places[:6]]

    return details


@st.cache_data(ttl=3600, show_spinner=False)
def get_plant_explorer_details(
    accepted_scientific_name: str,
    gbif_key: Optional[int] = None,
    inat_id: Optional[int] = None,
    timeout: float = _DEFAULT_TIMEOUT,
) -> Dict[str, Any]:
    """Cached lazy lookup of full taxonomy, observations, and references for one taxon."""
    return _get_plant_explorer_details_uncached(
        accepted_scientific_name=accepted_scientific_name,
        gbif_key=gbif_key,
        inat_id=inat_id,
        timeout=timeout,
    )


def search_global_plants(query: str, timeout: float = 10.0) -> Dict[str, Any]:
    """Backward-compatible wrapper around Global Plant Explorer."""
    return explore_global_plants(query=query, timeout=timeout)
