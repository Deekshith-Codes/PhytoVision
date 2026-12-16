"""
PhytoVision — Global Plant Explorer page
Free public botanical search engine across GBIF, iNaturalist, Wikipedia,
and verified Kew POWO external reference links.
"""
from __future__ import annotations

import html
from typing import Any, Dict, List

import streamlit as st

from model_utils import get_species_enrichment
from services.botanical_search import (
    CURATED_SUGGESTIONS,
    explore_global_plants,
    get_plant_explorer_details,
    suggest_plant_names,
)
from ui.components import render_page_header, resolve_species_asset
from ui.floating_chat import set_active_plant_context
from ui.sidebar import navigate_to


def _trigger_search(term: str) -> None:
    """Set query state, reset to page 1, and clear any open detail view."""
    st.session_state["global_plant_search_query"] = term
    st.session_state["pv_explorer_page"] = 1
    st.session_state.pop("pv_explorer_selected", None)


def _render_badges_html(item: Dict[str, Any]) -> str:
    """Render match-type and source badges cleanly."""
    match_type = item.get("match_type", "Close Match")
    is_strong = match_type in {"Exact Match", "Common Name Match", "Genus / Species Match", "Family Match"}
    match_cls = "pv-exp-badge-exact" if is_strong else "pv-exp-badge-approx"
    parts = [f'<span class="pv-exp-badge {match_cls}">{html.escape(match_type)}</span>']
    for src in item.get("sources") or []:
        parts.append(f'<span class="pv-exp-badge pv-exp-badge-src">{html.escape(src)}</span>')
    return " ".join(parts)


def _render_plant_details(item: Dict[str, Any]) -> None:
    """Render the full Plant Details view for a selected global taxon."""
    sci = item.get("accepted_scientific_name", "Information unavailable")
    common_primary = item.get("common_name", "Information unavailable")

    if st.button("← Back to Search Results", key="pv_exp_back", type="secondary"):
        st.session_state.pop("pv_explorer_selected", None)
        st.rerun()

    with st.spinner(f"Loading botanical details for {sci}..."):
        details = get_plant_explorer_details(
            accepted_scientific_name=sci,
            gbif_key=item.get("gbif_key"),
            inat_id=item.get("inat_id"),
        )

    if details.get("provider_warnings"):
        st.warning("Some external detail sources were temporarily unavailable: " + " · ".join(details["provider_warnings"]))

    # Hero card
    with st.container(border=True):
        c_img, c_info = st.columns([1, 2.2], gap="medium")
        with c_img:
            if item.get("photo_url"):
                lic = item.get("photo_license") or "Verified Open License"
                attr = item.get("photo_attribution") or "Contributor"
                st.image(item["photo_url"], width="stretch")
                st.caption(f"Source: {item.get('photo_source', 'External')} · License: {lic} · {attr}")
            else:
                st.markdown(
                    '<div class="pv-part-placeholder" style="min-height:170px;">'
                    "<strong>No licensed photo available</strong></div>",
                    unsafe_allow_html=True,
                )
        with c_info:
            merged_cns: List[str] = []
            for cn in (item.get("common_names") or []) + (details.get("common_names") or []):
                if cn and cn.lower() not in {x.lower() for x in merged_cns}:
                    merged_cns.append(cn)
            cn_display = ", ".join(merged_cns) if merged_cns else common_primary
            syn_list = details.get("synonyms") or []
            syn_display = ", ".join(syn_list) if syn_list else "Information unavailable"

            st.markdown(
                f"""
                <div class="pv-exp-detail-hero">
                    <div class="pv-exp-badges">{_render_badges_html(item)}</div>
                    <h2><i>{html.escape(sci)}</i> {html.escape(item.get('authorship', ''))}</h2>
                    <p><b>Common names:</b> {html.escape(cn_display)}</p>
                    <p><b>Accepted scientific name:</b> <i>{html.escape(sci)}</i> · <b>Rank:</b> {html.escape(item.get('rank', 'Information unavailable'))}</p>
                    <p><b>Synonyms:</b> {html.escape(syn_display)}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Taxonomy
    st.markdown('<p class="section-title">🔬 Taxonomy</p>', unsafe_allow_html=True)
    tax = details.get("taxonomy") or {}
    tax_cells = "".join(
        f'<div class="pv-exp-tax-item"><span class="pv-exp-tax-lbl">{html.escape(k)}</span>'
        f'<span class="pv-exp-tax-val">{html.escape(str(v))}</span></div>'
        for k, v in tax.items()
    )
    st.markdown(f'<div class="pv-exp-tax-grid">{tax_cells}</div>', unsafe_allow_html=True)

    # Description & Morphology
    col_d, col_m = st.columns(2, gap="medium")
    with col_d:
        st.markdown('<p class="section-title">📖 Description</p>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="info-card"><p>{html.escape(details.get("description") or "Information unavailable")}</p></div>',
            unsafe_allow_html=True,
        )
    with col_m:
        st.markdown('<p class="section-title">🌿 Morphological Characteristics</p>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="info-card"><p>{html.escape(details.get("morphology") or "Information unavailable")}</p></div>',
            unsafe_allow_html=True,
        )

    # Distribution & Habitat
    col_dist, col_hab = st.columns(2, gap="medium")
    with col_dist:
        st.markdown('<p class="section-title">🗺️ Distribution</p>', unsafe_allow_html=True)
        dist_list = details.get("distribution") or []
        dist_text = ", ".join(dist_list) if dist_list else "Information unavailable"
        st.markdown(f'<div class="info-card"><p>{html.escape(dist_text)}</p></div>', unsafe_allow_html=True)
    with col_hab:
        st.markdown('<p class="section-title">🏞️ Habitat</p>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="info-card"><p>{html.escape(details.get("habitat") or "Information unavailable")}</p></div>',
            unsafe_allow_html=True,
        )

    # Observations & Photographs
    st.markdown('<p class="section-title">📷 Observations &amp; Licensed Photographs</p>', unsafe_allow_html=True)
    observations = details.get("observations") or []
    if observations:
        obs_cols = st.columns(3, gap="small")
        for idx, obs in enumerate(observations):
            with obs_cols[idx % 3]:
                with st.container(border=True):
                    st.image(obs["photo_url"], width="stretch")
                    st.caption(
                        f"{obs['place']} · {obs['observed_on']} | "
                        f"Source: {obs['source']} · License: {obs['license']} · {obs['attribution']}"
                    )
                    if obs.get("observation_url"):
                        st.markdown(
                            f'<a href="{html.escape(obs["observation_url"], quote=True)}" target="_blank" rel="noopener noreferrer">View observation ↗</a>',
                            unsafe_allow_html=True,
                        )
    else:
        st.markdown('<div class="info-card"><p>Information unavailable</p></div>', unsafe_allow_html=True)

    # External Botanical References
    st.markdown('<p class="section-title">🔗 External Botanical References</p>', unsafe_allow_html=True)
    refs = details.get("references") or {}
    ref_links: List[str] = []
    if refs.get("gbif_url"):
        ref_links.append(
            f'<a href="{html.escape(refs["gbif_url"], quote=True)}" target="_blank" rel="noopener noreferrer">GBIF Taxon Record ↗</a>'
        )
    if refs.get("inat_url"):
        ref_links.append(
            f'<a href="{html.escape(refs["inat_url"], quote=True)}" target="_blank" rel="noopener noreferrer">iNaturalist Taxon Page ↗</a>'
        )
    if refs.get("wikipedia_url"):
        ref_links.append(
            f'<a href="{html.escape(refs["wikipedia_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Wikipedia Article ↗</a>'
        )
    if refs.get("kew_powo_url"):
        ref_links.append(
            f'<a href="{html.escape(refs["kew_powo_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Kew POWO (External Reference Link) ↗</a>'
        )
    st.markdown(
        f'<div class="info-card"><p>{" · ".join(ref_links) if ref_links else "Information unavailable"}</p></div>',
        unsafe_allow_html=True,
    )


def render_plant_search() -> None:
    render_page_header(
        "🌍",
        "Global Plant Explorer",
        "Free open botanical search engine across GBIF, iNaturalist, Wikipedia, and Kew POWO reference links.",
        eyebrow="WORLDWIDE PLANT TAXONOMY & OBSERVATIONS",
    )

    st.markdown(
        """
        <div class="evidence-note">
            ℹ️ <b>Classifier Scope Distinction:</b> Plants discovered via Global Plant Explorer come from
            public botanical APIs (<b>GBIF</b>, <b>iNaturalist</b>, <b>Wikipedia</b>, and <b>Kew POWO</b> links).
            Any species outside PhytoVision's <b>17 trained classes</b> is <b>not supported</b> by the image classifier.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "pv_explorer_page" not in st.session_state:
        st.session_state["pv_explorer_page"] = 1

    # Search Bar + Filters
    with st.container(border=True):
        col_in, col_btn = st.columns([4, 1], gap="small")
        with col_in:
            query = st.text_input(
                "Search worldwide plants by common name, scientific name, synonym, or family",
                placeholder="e.g., Ocimum tenuiflorum, Tulsi, Hibiscus rosa-sinensis, Aloe vera...",
                key="global_plant_search_query",
            )
        with col_btn:
            st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
            run_search = st.button("🔎 Search", type="primary", width="stretch")

        f1, f2, f3 = st.columns(3, gap="small")
        with f1:
            rank_choice = st.selectbox(
                "Taxonomic Rank",
                ["All Ranks", "Species", "Genus", "Family"],
                key="pv_exp_rank",
            )
        with f2:
            match_choice = st.selectbox(
                "Match Filter",
                ["All Matches", "Exact & Close Only"],
                key="pv_exp_match",
            )
        with f3:
            source_choice = st.selectbox(
                "Data Source",
                ["All Sources", "GBIF", "iNaturalist"],
                key="pv_exp_source",
            )

        # Debounced / cached suggestions (only calls GBIF suggest when query >= 3 chars and search ran or changed)
        q_clean = (query or "").strip()
        if len(q_clean) >= 3 and run_search:
            live_sugs = suggest_plant_names(q_clean, limit=5)
            if live_sugs:
                st.caption("Related taxonomic suggestions:")
                sug_cols = st.columns(len(live_sugs), gap="small")
                for idx, sug in enumerate(live_sugs):
                    with sug_cols[idx]:
                        if st.button(sug, key=f"pv_exp_live_sug_{idx}", type="secondary", width="stretch"):
                            _trigger_search(sug)
                            st.rerun()
        else:
            st.caption("Try popular worldwide botanical searches:")
            chip_cols = st.columns(4, gap="small")
            for idx, (sci, common_lbl) in enumerate(CURATED_SUGGESTIONS[:4]):
                with chip_cols[idx]:
                    if st.button(f"🌿 {common_lbl}", key=f"pv_exp_chip_{idx}", type="secondary", width="stretch"):
                        _trigger_search(sci)
                        st.rerun()

    if run_search:
        st.session_state["pv_explorer_page"] = 1
        st.session_state.pop("pv_explorer_selected", None)

    # Render Plant Details view if a user clicked View Details
    selected_taxon = st.session_state.get("pv_explorer_selected")
    if isinstance(selected_taxon, dict) and q_clean:
        _render_plant_details(selected_taxon)
        return

    if not run_search and not q_clean:
        st.info("Enter a common name, scientific name, synonym, or family above — or pick a suggestion — to explore plants worldwide.")
        return

    rank_param = {"All Ranks": "ALL", "Species": "SPECIES", "Genus": "GENUS", "Family": "FAMILY"}[rank_choice]
    match_param = "EXACT" if match_choice == "Exact & Close Only" else "ALL"
    source_param = {"All Sources": "ALL", "GBIF": "GBIF", "iNaturalist": "INATURALIST"}[source_choice]
    current_page = int(st.session_state.get("pv_explorer_page", 1) or 1)

    with st.spinner("Searching GBIF, iNaturalist, and Wikipedia..."):
        res = explore_global_plants(
            q_clean,
            rank=rank_param,
            source_filter=source_param,
            match_filter=match_param,
            page=current_page,
            page_size=8,
        )

    # Classifier separation banner
    if res["in_classifier"]:
        matched_sp = res["classifier_species"]
        set_active_plant_context(matched_sp)
        enr = get_species_enrichment(matched_sp or "")
        local_img = resolve_species_asset(enr.get("image_path"))
        st.success(
            f"✅ **{matched_sp}** IS one of the **17 species supported** by PhytoVision's image classifier."
        )
        with st.container(border=True):
            c_img, c_txt = st.columns([1, 3], gap="medium")
            with c_img:
                if local_img is not None:
                    st.image(str(local_img), width="stretch")
                else:
                    st.markdown(
                        '<div class="pv-part-placeholder" style="min-height:110px;"><strong>Local Profile</strong></div>',
                        unsafe_allow_html=True,
                    )
            with c_txt:
                st.markdown(
                    f"**🌿 {matched_sp}** is available locally with 4-part visuals, cultivation notes, and cultivars."
                )
                if st.button(f"📚 Open {matched_sp} in Plant Information →", key="gsearch_jump_local"):
                    st.session_state["pv_pending_species"] = matched_sp
                    navigate_to("Plant Information")
                    st.rerun()
    elif res["query"]:
        set_active_plant_context(None)
        st.warning(
            f"⚠️ **'{res['query']}' is external to PhytoVision's 17-species image classifier.** "
            "It cannot be identified by the image classifier; records below come from public botanical sources."
        )

    if res.get("provider_warnings") and res.get("results"):
        st.info("Partial results shown — unavailable provider(s): " + " · ".join(res["provider_warnings"]))

    if res.get("weak_matches_only"):
        st.info(
            f"No strong exact or common-name match was found for '{res['query']}'. "
            "Showing approximate or related taxonomic matches below."
        )

    if res.get("error"):
        st.error(f"❌ {res['error']}")

    results = res.get("results") or []
    if results:
        st.markdown(
            f'<p class="section-title">🌿 Matching Botanical Taxa (Page {current_page})</p>',
            unsafe_allow_html=True,
        )
        for row_start in range(0, len(results), 2):
            cols = st.columns(2, gap="medium")
            for offset in range(2):
                idx = row_start + offset
                if idx >= len(results):
                    break
                item = results[idx]
                with cols[offset]:
                    with st.container(border=True):
                        c_photo, c_body = st.columns([1, 1.8], gap="small")
                        with c_photo:
                            if item.get("photo_url"):
                                st.image(item["photo_url"], width="stretch")
                                lic_txt = item.get("photo_license") or "Open"
                                st.caption(f"{item.get('photo_source', 'External')} · {lic_txt}")
                            else:
                                st.markdown(
                                    '<div class="pv-part-placeholder" style="min-height:115px;">'
                                    "<strong>No licensed photo</strong></div>",
                                    unsafe_allow_html=True,
                                )
                        with c_body:
                            syn_note = ""
                            if item.get("match_type") == "Synonym Match" and item.get("matched_name"):
                                syn_note = (
                                    f'<p style="font-size:0.82rem; color:#516257;">'
                                    f'<b>Matched synonym:</b> <i>{html.escape(item["matched_name"])}</i></p>'
                                )
                            st.markdown(
                                f"""
                                <div class="pv-exp-card-body">
                                    <div class="pv-exp-badges">{_render_badges_html(item)}</div>
                                    <h3>{html.escape(item['common_name'])}</h3>
                                    <p class="pv-exp-sci"><i>{html.escape(item['accepted_scientific_name'])}</i> {html.escape(item.get('authorship', ''))}</p>
                                    {syn_note}
                                    <p><b>Family:</b> {html.escape(item['family'])} · <b>Rank:</b> {html.escape(item['rank'])}</p>
                                    <p class="pv-exp-desc">{html.escape(item['short_description'])}</p>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                        if st.button(
                            "🔎 View Details",
                            key=f"pv_exp_detail_{current_page}_{idx}_{item['id']}",
                            width="stretch",
                        ):
                            st.session_state["pv_explorer_selected"] = item
                            st.rerun()

        # Pagination controls
        p1, p2, p3 = st.columns([1, 2, 1], gap="small")
        with p1:
            if st.button("← Previous Page", key="pv_exp_prev", disabled=(current_page <= 1), width="stretch"):
                st.session_state["pv_explorer_page"] = max(1, current_page - 1)
                st.rerun()
        with p2:
            st.markdown(
                f'<div style="text-align:center; padding-top:0.45rem; color:#516257; font-size:0.9rem;">'
                f"Page <b>{current_page}</b> · Showing {len(results)} results</div>",
                unsafe_allow_html=True,
            )
        with p3:
            if st.button("Next Page →", key="pv_exp_next", disabled=(not res.get("has_more")), width="stretch"):
                st.session_state["pv_explorer_page"] = current_page + 1
                st.rerun()

    st.markdown(
        f'<div class="info-card"><p><b>Direct External Catalog Links:</b> '
        f'<a href="{html.escape(res["kew_search_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Kew POWO (External Reference Link) ↗</a> · '
        f'<a href="{html.escape(res["gbif_search_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Search GBIF ↗</a></p></div>',
        unsafe_allow_html=True,
    )
