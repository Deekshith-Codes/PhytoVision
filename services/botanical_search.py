"""
PhytoVision — Global Plant Search Service
Searches botanical information beyond the 17 classifier species using
read-only GBIF Species API, Wikipedia REST API, and Kew POWO reference links.
"""
from __future__ import annotations

from typing import Any, Dict, List
from urllib.parse import quote

import httpx

from model_utils import format_species_name, get_plant_info, load_class_names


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


def search_global_plants(query: str, timeout: float = 10.0) -> Dict[str, Any]:
    """
    Search GBIF Species API and Wikipedia REST API for a plant name.
    Returns structured results, official Kew/GBIF links, classifier scope flag,
    and safe error information on network failures.
    """
    q = (query or "").strip()
    if not q:
        return {
            "success": False,
            "query": "",
            "in_classifier": False,
            "classifier_species": None,
            "results": [],
            "error": "Please enter a common or scientific plant name to search.",
        }

    in_clf, clf_name = is_in_classifier_dataset(q)
    encoded_q = quote(q)
    kew_search_url = f"https://powo.science.kew.org/results?q={encoded_q}"
    gbif_search_url = f"https://www.gbif.org/species/search?q={encoded_q}"

    results: List[Dict[str, Any]] = []
    network_errors: List[str] = []

    # 1. Query GBIF Species API (Plantae kingdomKey=6)
    try:
        gbif_resp = httpx.get(
            "https://api.gbif.org/v1/species/search",
            params={"q": q, "rank": "SPECIES", "highertaxonKey": 6, "limit": 5},
            timeout=timeout,
        )
        if gbif_resp.status_code == 200:
            items = gbif_resp.json().get("results", []) or []
            seen_canonical = set()
            for item in items:
                canonical = (item.get("canonicalName") or item.get("scientificName") or "").strip()
                if not canonical or canonical.lower() in seen_canonical:
                    continue
                seen_canonical.add(canonical.lower())
                usage_key = item.get("key")
                vernaculars = [
                    v.get("vernacularName")
                    for v in (item.get("vernacularNames") or [])
                    if isinstance(v, dict) and v.get("vernacularName")
                ][:3]
                results.append(
                    {
                        "source": "GBIF",
                        "scientific_name": canonical,
                        "authorship": item.get("authorship", ""),
                        "family": item.get("family", "N/A"),
                        "order": item.get("order", "N/A"),
                        "taxonomic_status": item.get("taxonomicStatus", "N/A"),
                        "common_names": vernaculars,
                        "gbif_url": f"https://www.gbif.org/species/{usage_key}" if usage_key else gbif_search_url,
                        "kew_url": f"https://powo.science.kew.org/results?q={quote(canonical)}",
                    }
                )
        else:
            network_errors.append(f"GBIF returned HTTP {gbif_resp.status_code}")
    except httpx.TimeoutException:
        network_errors.append("GBIF request timed out.")
    except httpx.HTTPError:
        network_errors.append("Could not reach GBIF API (network unavailable).")

    # 2. Query Wikipedia REST summary for accessible botanical description & thumbnail
    wiki_summary: Dict[str, Any] | None = None
    wiki_target = results[0]["scientific_name"] if results else q
    try:
        wiki_resp = httpx.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(wiki_target.replace(' ', '_'))}",
            headers={"User-Agent": "PhytoVision-Botanical-App/1.0"},
            timeout=timeout,
            follow_redirects=True,
        )
        if wiki_resp.status_code == 200:
            wj = wiki_resp.json()
            if wj.get("type") != "disambiguation" and wj.get("extract"):
                wiki_summary = {
                    "title": wj.get("title", wiki_target),
                    "extract": wj.get("extract", ""),
                    "url": (wj.get("content_urls") or {}).get("desktop", {}).get("page"),
                    "thumbnail": (wj.get("thumbnail") or {}).get("source"),
                }
    except httpx.HTTPError:
        pass

    if not results and not wiki_summary and network_errors:
        return {
            "success": False,
            "query": q,
            "in_classifier": in_clf,
            "classifier_species": clf_name,
            "results": [],
            "wiki_summary": None,
            "kew_search_url": kew_search_url,
            "gbif_search_url": gbif_search_url,
            "error": " · ".join(network_errors),
        }

    return {
        "success": True,
        "query": q,
        "in_classifier": in_clf,
        "classifier_species": clf_name,
        "results": results,
        "wiki_summary": wiki_summary,
        "kew_search_url": kew_search_url,
        "gbif_search_url": gbif_search_url,
        "error": None if (results or wiki_summary) else f"No matching botanical records found for '{q}'.",
    }
