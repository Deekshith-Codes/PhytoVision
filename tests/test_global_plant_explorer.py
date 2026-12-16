"""Comprehensive unit, mocking, caching, and Streamlit AppTest suite for Global Plant Explorer."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict

import httpx
import pytest
from streamlit.testing.v1 import AppTest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("KERAS_HOME", str(Path(tempfile.gettempdir()) / "phytovision_keras_test"))

from services import botanical_search as bs  # noqa: E402


class _FakeResponse:
    def __init__(self, status_code: int, payload: Any) -> None:
        self.status_code = status_code
        self._payload = payload

    def json(self) -> Any:
        return self._payload


def _install_mock_httpx(monkeypatch: pytest.MonkeyPatch, fail_providers: set[str] | None = None) -> Dict[str, int]:
    """Mock httpx.get across GBIF, iNaturalist, and Wikipedia with call counting."""
    fail = fail_providers or set()
    calls: Dict[str, int] = {"gbif": 0, "inat": 0, "wiki": 0}

    def _fake_get(url: str, **kwargs: Any) -> _FakeResponse:
        params = kwargs.get("params") or {}
        if "api.gbif.org" in url:
            calls["gbif"] += 1
            if "GBIF" in fail:
                raise httpx.TimeoutException("GBIF timeout")
            if "GBIF_429" in fail:
                return _FakeResponse(429, {})
            if url.endswith("/species/match"):
                q = (params.get("name") or "").lower()
                if q == "ocimum tenuiflorum":
                    return _FakeResponse(200, {"matchType": "EXACT", "usageKey": 2927098})
                if q == "ocimm tenuiflorum":
                    return _FakeResponse(200, {"matchType": "FUZZY", "usageKey": 2927098})
                return _FakeResponse(200, {"matchType": "NONE"})
            if url.endswith("/species/search"):
                q = (params.get("q") or "").lower()
                offset = int(params.get("offset") or 0)
                if "mango" in q or "mangifera" in q:
                    return _FakeResponse(
                        200,
                        {
                            "count": 2,
                            "results": [
                                {
                                    "key": 3190638,
                                    "canonicalName": "Mangifera indica",
                                    "authorship": "L.",
                                    "family": "Anacardiaceae",
                                    "order": "Sapindales",
                                    "genus": "Mangifera",
                                    "rank": "SPECIES",
                                    "taxonomicStatus": "ACCEPTED",
                                    "vernacularNames": [{"vernacularName": "Mango"}],
                                },
                                {
                                    "key": 3190640,
                                    "canonicalName": "Mangifera laurina",
                                    "authorship": "Blume",
                                    "family": "Anacardiaceae",
                                    "order": "Sapindales",
                                    "genus": "Mangifera",
                                    "rank": "SPECIES",
                                    "taxonomicStatus": "ACCEPTED",
                                    "vernacularNames": [{"vernacularName": "Malaysian Mango"}],
                                },
                            ],
                        },
                    )
                if offset >= 8:
                    return _FakeResponse(
                        200,
                        {
                            "count": 12,
                            "results": [
                                {
                                    "key": 2927105,
                                    "canonicalName": "Ocimum basilicum",
                                    "authorship": "L.",
                                    "family": "Lamiaceae",
                                    "order": "Lamiales",
                                    "genus": "Ocimum",
                                    "rank": "SPECIES",
                                    "taxonomicStatus": "ACCEPTED",
                                    "vernacularNames": [{"vernacularName": "Sweet Basil"}],
                                }
                            ],
                        },
                    )
                return _FakeResponse(
                    200,
                    {
                        "count": 12,
                        "results": [
                            {
                                "key": 2927098,
                                "canonicalName": "Ocimum tenuiflorum",
                                "authorship": "L.",
                                "family": "Lamiaceae",
                                "order": "Lamiales",
                                "genus": "Ocimum",
                                "rank": "SPECIES",
                                "taxonomicStatus": "ACCEPTED",
                                "vernacularNames": [{"vernacularName": "Tulsi"}, {"vernacularName": "Holy Basil"}],
                            },
                            {
                                "key": 2927099,
                                "acceptedKey": 2927098,
                                "accepted": "Ocimum tenuiflorum",
                                "canonicalName": "Ocimum sanctum",
                                "authorship": "L.",
                                "family": "Lamiaceae",
                                "order": "Lamiales",
                                "genus": "Ocimum",
                                "rank": "SPECIES",
                                "taxonomicStatus": "SYNONYM",
                                "vernacularNames": [{"vernacularName": "Holy Basil"}],
                            },
                        ],
                    },
                )
            if url.endswith("/species/2927098"):
                return _FakeResponse(
                    200,
                    {
                        "key": 2927098,
                        "kingdom": "Plantae",
                        "phylum": "Tracheophyta",
                        "class": "Magnoliopsida",
                        "order": "Lamiales",
                        "family": "Lamiaceae",
                        "genus": "Ocimum",
                        "canonicalName": "Ocimum tenuiflorum",
                        "taxonomicStatus": "ACCEPTED",
                    },
                )
            if url.endswith("/vernacularNames"):
                return _FakeResponse(200, {"results": [{"vernacularName": "Tulsi"}]})
            if url.endswith("/synonyms"):
                return _FakeResponse(200, {"results": [{"canonicalName": "Ocimum sanctum"}]})
            if url.endswith("/distributions"):
                return _FakeResponse(200, {"results": [{"locality": "India", "establishmentMeans": "NATIVE"}]})
            if url.endswith("/descriptions"):
                return _FakeResponse(200, {"results": []})
            if url.endswith("/species/suggest"):
                return _FakeResponse(200, [{"canonicalName": "Ocimum tenuiflorum"}, {"canonicalName": "Ocimum basilicum"}])

        if "api.inaturalist.org" in url:
            calls["inat"] += 1
            if "iNaturalist" in fail:
                raise httpx.ConnectError("iNaturalist unreachable")
            if url.endswith("/taxa"):
                q = (params.get("q") or "").lower()
                page_num = int(params.get("page") or 1)
                if page_num >= 2:
                    return _FakeResponse(
                        200,
                        {
                            "total_results": 12,
                            "results": [
                                {
                                    "id": 128099,
                                    "name": "Ocimum basilicum",
                                    "rank": "species",
                                    "preferred_common_name": "Sweet Basil",
                                    "observations_count": 4100,
                                }
                            ],
                        },
                    )
                if "mango" in q or "mangifera" in q:
                    return _FakeResponse(
                        200,
                        {
                            "total_results": 2,
                            "results": [
                                {
                                    "id": 48870,
                                    "name": "Mangifera indica",
                                    "rank": "species",
                                    "preferred_common_name": "Mango",
                                    "observations_count": 5000,
                                    "default_photo": {
                                        "medium_url": "https://example.org/mango.jpg",
                                        "license_code": "cc-by",
                                        "attribution": "(c) Observer",
                                    },
                                },
                                {
                                    "id": 99999,
                                    "name": "Mangifera laurina",
                                    "rank": "species",
                                    "preferred_common_name": "Malaysian Mango",
                                    "default_photo": {
                                        "medium_url": "https://example.org/unclear.jpg",
                                        "license_code": None,  # Unclear license -> MUST be omitted
                                        "attribution": "All rights reserved",
                                    },
                                },
                            ],
                        },
                    )
                return _FakeResponse(
                    200,
                    {
                        "total_results": 12,
                        "results": [
                            {
                                "id": 128095,
                                "name": "Ocimum tenuiflorum",
                                "rank": "species",
                                "preferred_common_name": "Holy Basil",
                                "observations_count": 3200,
                                "wikipedia_summary": "Aromatic perennial plant in the family Lamiaceae.",
                                "default_photo": {
                                    "medium_url": "https://example.org/tulsi.jpg",
                                    "license_code": "cc-by-sa",
                                    "attribution": "(c) Botanist",
                                },
                            }
                        ],
                    },
                )
            if url.endswith("/observations"):
                return _FakeResponse(
                    200,
                    {
                        "results": [
                            {
                                "id": 111,
                                "uri": "https://www.inaturalist.org/observations/111",
                                "place_guess": "Bengaluru, India",
                                "observed_on_string": "2025-08-12",
                                "user": {"name": "Dr. Flora"},
                                "photos": [
                                    {
                                        "url": "https://example.org/obs_square.jpg",
                                        "license_code": "cc0",
                                        "attribution": "CC0",
                                    }
                                ],
                            }
                        ]
                    },
                )

        if "wikipedia.org" in url:
            calls["wiki"] += 1
            if "Wikipedia" in fail:
                raise httpx.HTTPError("Wiki down")
            if "/page/summary/" in url:
                return _FakeResponse(
                    200,
                    {
                        "title": "Ocimum tenuiflorum",
                        "extract": "Ocimum tenuiflorum, commonly known as holy basil or tulsi, is an aromatic perennial plant.",
                        "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Ocimum_tenuiflorum"}},
                    },
                )
            return _FakeResponse(200, ["", []])

        return _FakeResponse(404, {})

    monkeypatch.setattr(bs.httpx, "get", _fake_get)
    monkeypatch.setattr(bs, "_MIN_PROVIDER_INTERVAL_SEC", 0.0)
    return calls


def test_invalid_and_empty_searches_make_zero_api_calls(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _install_mock_httpx(monkeypatch)
    bs.explore_global_plants.clear()

    for bad_q in ["", "   ", "a", "12345", "???"]:
        res = bs.explore_global_plants(bad_q)
        assert res["success"] is False
        assert res["results"] == []
        assert res["error"]

    assert calls == {"gbif": 0, "inat": 0, "wiki": 0}


def test_external_species_common_and_scientific_names_and_dedup(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_mock_httpx(monkeypatch)
    bs.explore_global_plants.clear()

    # Scientific name outside 17 trained classes
    res_sci = bs.explore_global_plants("Ocimum tenuiflorum")
    assert res_sci["success"] is True
    assert res_sci["in_classifier"] is False
    assert len(res_sci["results"]) == 1  # Synonym + iNat record for same acceptedKey/name merged cleanly
    rec = res_sci["results"][0]
    assert rec["accepted_scientific_name"] == "Ocimum tenuiflorum"
    assert rec["match_type"] == "Exact Match"
    assert set(rec["sources"]) == {"GBIF", "iNaturalist", "Wikipedia"}
    assert rec["photo_url"] == "https://example.org/tulsi.jpg"
    assert rec["photo_license"] == "CC-BY-SA"
    assert "powo.science.kew.org" in rec["kew_url"]

    # Common name outside 17 trained classes
    bs.explore_global_plants.clear()
    res_common = bs.explore_global_plants("Tulsi")
    assert res_common["success"] is True
    assert res_common["in_classifier"] is False
    assert res_common["results"][0]["match_type"] == "Common Name Match"


def test_distinct_species_not_merged_and_unclear_image_license_omitted(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_mock_httpx(monkeypatch)
    bs.explore_global_plants.clear()

    res = bs.explore_global_plants("Mango")
    assert res["success"] is True
    assert res["in_classifier"] is True
    assert res["classifier_species"] == "Mango"
    names = [r["accepted_scientific_name"] for r in res["results"]]
    # Mangifera indica and Mangifera laurina must remain separate species cards!
    assert "Mangifera indica" in names
    assert "Mangifera laurina" in names
    laurina = next(r for r in res["results"] if r["accepted_scientific_name"] == "Mangifera laurina")
    # Unclear license -> photo_url MUST be None
    assert laurina["photo_url"] is None
    assert laurina["photo_license"] is None


def test_approximate_match_and_pagination(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_mock_httpx(monkeypatch)
    bs.explore_global_plants.clear()

    fuzzy = bs.explore_global_plants("Ocimm tenuiflorum")
    assert fuzzy["results"][0]["match_type"] == "Approximate Match"
    assert fuzzy["has_more"] is True

    page2 = bs.explore_global_plants("Ocimum", page=2, page_size=8)
    assert page2["results"][0]["accepted_scientific_name"] == "Ocimum basilicum"


def test_partial_provider_failure_and_all_providers_down(monkeypatch: pytest.MonkeyPatch) -> None:
    # Only GBIF fails -> iNaturalist + Wikipedia still succeed
    _install_mock_httpx(monkeypatch, fail_providers={"GBIF"})
    bs.explore_global_plants.clear()
    partial = bs.explore_global_plants("Ocimum tenuiflorum")
    assert partial["success"] is True
    assert len(partial["results"]) == 1
    assert partial["results"][0]["sources"] == ["iNaturalist", "Wikipedia"]
    assert any("GBIF" in w for w in partial["provider_warnings"])

    # All providers fail -> graceful error without crash
    _install_mock_httpx(monkeypatch, fail_providers={"GBIF", "iNaturalist", "Wikipedia"})
    bs.explore_global_plants.clear()
    down = bs.explore_global_plants("Ocimum tenuiflorum")
    assert down["success"] is False
    assert down["error"]


def test_caching_prevents_duplicate_http_calls_and_handles_429(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _install_mock_httpx(monkeypatch)
    bs.explore_global_plants.clear()

    bs.explore_global_plants("Ocimum tenuiflorum")
    snapshot = dict(calls)
    # Second identical call must be served entirely from @st.cache_data
    bs.explore_global_plants("Ocimum tenuiflorum")
    assert calls == snapshot

    # HTTP 429 rate-limit reported cleanly
    _install_mock_httpx(monkeypatch, fail_providers={"GBIF_429"})
    bs.explore_global_plants.clear()
    rate_res = bs.explore_global_plants("Ocimum tenuiflorum")
    assert any("429" in w for w in rate_res["provider_warnings"])


def test_details_missing_fields_show_information_unavailable_and_ui_flow(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_mock_httpx(monkeypatch)
    bs.explore_global_plants.clear()
    bs.get_plant_explorer_details.clear()

    details = bs.get_plant_explorer_details("Ocimum tenuiflorum", gbif_key=2927098, inat_id=128095)
    assert details["taxonomy"]["Family"] == "Lamiaceae"
    assert details["morphology"] == "Information unavailable"
    assert details["habitat"] == "Information unavailable"
    assert len(details["observations"]) == 1
    assert details["observations"][0]["license"] == "CC0"
    assert "powo.science.kew.org" in details["references"]["kew_powo_url"]

    # End-to-end AppTest on Global Plant Search -> View Details -> Back
    def _run_explorer() -> None:
        from pages_app.plant_search import render_plant_search

        render_plant_search()

    at = AppTest.from_function(_run_explorer, default_timeout=25)
    at.run()
    assert not at.exception

    at.text_input(key="global_plant_search_query").set_value("Ocimum tenuiflorum").run()
    search_btns = [b for b in at.button if "Search" in b.label]
    search_btns[0].click()
    at.run()
    assert not at.exception

    md = "\n".join(m.value for m in at.markdown)
    warnings_txt = "\n".join(w.value for w in at.warning)
    assert "Ocimum tenuiflorum" in md
    assert "Lamiaceae" in md
    assert "Exact Match" in md
    assert "external to PhytoVision's 17-species image classifier" in warnings_txt

    detail_btns = [b for b in at.button if "View Details" in b.label]
    assert len(detail_btns) >= 1
    detail_btns[0].click()
    at.run()
    assert not at.exception

    detail_md = "\n".join(m.value for m in at.markdown)
    assert "Information unavailable" in detail_md
    assert "Kew POWO (External Reference Link)" in detail_md

    back_btns = [b for b in at.button if "Back to Search Results" in b.label]
    assert len(back_btns) == 1
    back_btns[0].click()
    at.run()
    assert not at.exception


def test_rose_relevance_accepted_over_obscure_synonym(monkeypatch: pytest.MonkeyPatch) -> None:
    """Searching 'rose' must rank accepted Rosa taxa ahead of Roseanthus synonyms."""

    def _rose_get(url: str, **kwargs: Any) -> _FakeResponse:
        if "api.gbif.org" in url:
            if url.endswith("/species/search"):
                return _FakeResponse(
                    200,
                    {
                        "count": 2,
                        "results": [
                            {
                                "key": 777001,
                                "acceptedKey": 777002,
                                "accepted": "Polyclathra cucumerina Bertol.",
                                "canonicalName": "Roseanthus elongatus",
                                "family": "Cucurbitaceae",
                                "order": "Cucurbitales",
                                "rank": "SPECIES",
                                "taxonomicStatus": "SYNONYM",
                                "vernacularNames": [],
                            },
                            {
                                "key": 3002148,
                                "canonicalName": "Rosa canina",
                                "authorship": "L.",
                                "family": "Rosaceae",
                                "order": "Rosales",
                                "genus": "Rosa",
                                "rank": "SPECIES",
                                "taxonomicStatus": "ACCEPTED",
                                "vernacularNames": [{"vernacularName": "Dog Rose"}],
                            },
                        ],
                    },
                )
            if url.endswith("/species/777002"):
                return _FakeResponse(200, {"key": 777002, "canonicalName": "Polyclathra cucumerina"})
            return _FakeResponse(200, {"matchType": "NONE"})
        if "api.inaturalist.org" in url and url.endswith("/taxa"):
            return _FakeResponse(
                200,
                {
                    "total_results": 2,
                    "results": [
                        {
                            "id": 53438,
                            "name": "Rosa",
                            "rank": "genus",
                            "preferred_common_name": "Roses",
                            "observations_count": 150000,
                            "default_photo": {
                                "medium_url": "https://example.org/rosa.jpg",
                                "license_code": "cc-by",
                                "attribution": "Obs",
                            },
                        },
                        {
                            "id": 55926,
                            "name": "Rosa canina",
                            "rank": "species",
                            "preferred_common_name": "Dog Rose",
                            "observations_count": 45000,
                            "default_photo": {
                                "medium_url": "https://example.org/rosa_canina.jpg",
                                "license_code": "cc0",
                                "attribution": "Obs2",
                            },
                        },
                    ],
                },
            )
        return _FakeResponse(404, {})

    monkeypatch.setattr(bs.httpx, "get", _rose_get)
    monkeypatch.setattr(bs, "_MIN_PROVIDER_INTERVAL_SEC", 0.0)
    bs.explore_global_plants.clear()
    bs._resolve_gbif_accepted_canonical.clear()

    res = bs.explore_global_plants("rose")
    assert res["success"] is True
    assert res["weak_matches_only"] is False
    names = [r["accepted_scientific_name"] for r in res["results"]]
    assert names[0] == "Rosa"
    assert names[1] == "Rosa canina"
    assert names.index("Polyclathra cucumerina") > names.index("Rosa canina")
    poly = next(r for r in res["results"] if r["accepted_scientific_name"] == "Polyclathra cucumerina")
    assert poly["match_type"] == "Approximate Match"


def test_tulsi_dedup_and_accepted_priority(monkeypatch: pytest.MonkeyPatch) -> None:
    """Searching 'tulsi' must merge GBIF synonym & iNat accepted Ocimum tenuiflorum cleanly."""
    _install_mock_httpx(monkeypatch)
    bs.explore_global_plants.clear()
    bs._resolve_gbif_accepted_canonical.clear()

    res = bs.explore_global_plants("tulsi")
    assert res["success"] is True
    assert len(res["results"]) == 1
    top = res["results"][0]
    assert top["accepted_scientific_name"] == "Ocimum tenuiflorum"
    assert top["taxonomic_status"] == "Accepted"
    assert top["match_type"] == "Common Name Match"
    assert set(top["sources"]) == {"GBIF", "iNaturalist", "Wikipedia"}


def test_rafflesia_relevance_over_substring_species(monkeypatch: pytest.MonkeyPatch) -> None:
    """Searching 'rafflesia' must rank Rafflesia taxa ahead of Nepenthes rafflesiana."""

    def _rafflesia_get(url: str, **kwargs: Any) -> _FakeResponse:
        if "api.gbif.org" in url and url.endswith("/species/search"):
            return _FakeResponse(
                200,
                {
                    "count": 3,
                    "results": [
                        {
                            "key": 3702210,
                            "canonicalName": "Nepenthes rafflesiana",
                            "family": "Nepenthaceae",
                            "rank": "SPECIES",
                            "taxonomicStatus": "ACCEPTED",
                            "vernacularNames": [{"vernacularName": "Raffles' pitcher-plant"}],
                        },
                        {
                            "key": 7279702,
                            "canonicalName": "Rafflesia keithii",
                            "family": "Rafflesiaceae",
                            "rank": "SPECIES",
                            "taxonomicStatus": "ACCEPTED",
                            "vernacularNames": [],
                        },
                        {
                            "key": 7279699,
                            "canonicalName": "Rafflesia",
                            "family": "Rafflesiaceae",
                            "rank": "GENUS",
                            "taxonomicStatus": "ACCEPTED",
                            "vernacularNames": [],
                        },
                    ],
                },
            )
        return _FakeResponse(404, {})

    monkeypatch.setattr(bs.httpx, "get", _rafflesia_get)
    monkeypatch.setattr(bs, "_MIN_PROVIDER_INTERVAL_SEC", 0.0)
    bs.explore_global_plants.clear()

    res = bs.explore_global_plants("rafflesia")
    assert res["success"] is True
    names = [r["accepted_scientific_name"] for r in res["results"]]
    assert names[0] == "Rafflesia"
    assert res["results"][0]["rank"] == "Genus"
    assert names[1] == "Rafflesia keithii"
    assert res["results"][1]["match_type"] == "Genus / Species Match"
    assert names[2] == "Nepenthes rafflesiana"
    assert res["results"][2]["match_type"] == "Approximate Match"


def test_weak_matches_only_flag_and_ui_notice(monkeypatch: pytest.MonkeyPatch) -> None:
    """When only Approximate Match results exist, expose weak_matches_only and show UI notice."""

    def _weak_get(url: str, **kwargs: Any) -> _FakeResponse:
        if "api.gbif.org" in url and url.endswith("/species/search"):
            return _FakeResponse(
                200,
                {
                    "count": 1,
                    "results": [
                        {
                            "key": 999111,
                            "canonicalName": "Xylopia aromatica",
                            "family": "Annonaceae",
                            "rank": "SPECIES",
                            "taxonomicStatus": "ACCEPTED",
                            "vernacularNames": [],
                        }
                    ],
                },
            )
        return _FakeResponse(404, {})

    monkeypatch.setattr(bs.httpx, "get", _weak_get)
    monkeypatch.setattr(bs, "_MIN_PROVIDER_INTERVAL_SEC", 0.0)
    bs.explore_global_plants.clear()

    res = bs.explore_global_plants("xylop")
    assert res["success"] is True
    assert res["weak_matches_only"] is True

    def _run_explorer() -> None:
        from pages_app.plant_search import render_plant_search

        render_plant_search()

    at = AppTest.from_function(_run_explorer, default_timeout=20)
    at.run()
    at.text_input(key="global_plant_search_query").set_value("xylop").run()
    assert not at.exception
    info_msgs = "\n".join(i.value for i in at.info)
    assert "No strong exact or common-name match was found" in info_msgs
