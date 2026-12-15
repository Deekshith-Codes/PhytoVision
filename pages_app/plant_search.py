"""
PhytoVision — Global Plant Search page (Figma Botanical Redesign)
Search taxonomy and references beyond the 17 image-classifier species via GBIF, Kew POWO, and Wikipedia.
"""
from __future__ import annotations

import html
import streamlit as st

from model_utils import get_species_enrichment
from services.botanical_search import search_global_plants
from ui.components import render_page_header, resolve_species_asset
from ui.floating_chat import set_active_plant_context
from ui.sidebar import navigate_to


def render_plant_search() -> None:
    render_page_header(
        "🌍",
        "Global Plant Search",
        "Search botanical records beyond the 17 trained classifier species via GBIF, Kew POWO, and Wikipedia.",
        eyebrow="EXTERNAL BOTANICAL REFERENCE",
    )

    st.markdown(
        """
        <div class="evidence-note">
            ℹ️ <b>Classifier Scope Distinction:</b> Plants found through this search are retrieved from
            external botanical databases (<b>GBIF</b>, <b>Kew POWO</b>, and <b>Wikipedia</b>). Any taxon
            outside PhytoVision's <b>17 trained classes</b> cannot be identified by the image classifier.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        col_in, col_btn = st.columns([4, 1], gap="small")
        with col_in:
            query = st.text_input(
                "Enter a common or scientific plant name",
                placeholder="e.g., Hibiscus rosa-sinensis, Tulsi, Aloe vera, Rosa...",
                key="global_plant_search_query",
            )
        with col_btn:
            st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
            run_search = st.button("🔎 Search", type="primary", width="stretch")

    if not run_search and not query.strip():
        st.info("Enter a common or scientific plant name above and click **Search** to query GBIF and Kew POWO.")
        return

    with st.spinner("Searching GBIF and botanical references..."):
        res = search_global_plants(query)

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
            "Results below come strictly from external botanical sources."
        )

    if res.get("error"):
        st.error(f"❌ {res['error']}")

    wiki = res.get("wiki_summary")
    if wiki:
        st.markdown('<p class="section-title">📖 Botanical Overview (Wikipedia)</p>', unsafe_allow_html=True)
        with st.container(border=True):
            if wiki.get("thumbnail"):
                c1, c2 = st.columns([1, 2.5], gap="medium")
                with c1:
                    st.image(wiki["thumbnail"], caption=wiki["title"], width="stretch")
                with c2:
                    st.markdown(
                        f"<h3>{html.escape(wiki['title'])}</h3><p>{html.escape(wiki['extract'])}</p>"
                        + (
                            f'<p style="margin-top:0.5rem;"><a href="{html.escape(wiki["url"], quote=True)}" target="_blank" rel="noopener noreferrer">Read full article ↗</a></p>'
                            if wiki.get("url")
                            else ""
                        ),
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown(
                    f"<h3>{html.escape(wiki['title'])}</h3><p>{html.escape(wiki['extract'])}</p>",
                    unsafe_allow_html=True,
                )

    if res.get("results"):
        st.markdown('<p class="section-title">🔬 GBIF Taxonomic Matches</p>', unsafe_allow_html=True)
        for item in res["results"]:
            common_str = ", ".join(item["common_names"]) if item["common_names"] else "N/A"
            st.markdown(
                f"""
                <div class="info-card">
                    <h3><i>{html.escape(item['scientific_name'])}</i> {html.escape(item['authorship'])}</h3>
                    <p><b>Family:</b> {html.escape(item['family'])} · <b>Order:</b> {html.escape(item['order'])} · <b>Status:</b> {html.escape(item['taxonomic_status'])}</p>
                    <p style="margin-top:0.35rem;"><b>Common names:</b> {html.escape(common_str)}</p>
                    <p style="margin-top:0.45rem;">
                        <a href="{html.escape(item['gbif_url'], quote=True)}" target="_blank" rel="noopener noreferrer">GBIF Species Record ↗</a> ·
                        <a href="{html.escape(item['kew_url'], quote=True)}" target="_blank" rel="noopener noreferrer">Kew POWO Search ↗</a>
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        f'<div class="info-card"><p><b>Direct Catalog Links:</b> '
        f'<a href="{html.escape(res["kew_search_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Search Kew POWO ↗</a> · '
        f'<a href="{html.escape(res["gbif_search_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Search GBIF ↗</a></p></div>',
        unsafe_allow_html=True,
    )
