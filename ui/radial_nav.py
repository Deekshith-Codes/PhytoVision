"""
PhytoVision — Left-Edge Semicircular Floating Radial Navigation Menu
Anchored at the left viewport boundary around the vertical middle, expanding inward toward the right.
"""
from __future__ import annotations

import html
import math

import streamlit as st
import streamlit.components.v1 as components

PAGES = [
    "Home",
    "Identify Plant",
    "Plant Information",
    "Global Plant Search",
    "About Project",
]

NAV_ITEMS = [
    {"page": "Home", "key": "pv_nav_home", "short": "Home", "angle": -72},
    {"page": "Identify Plant", "key": "pv_nav_identify", "short": "Identify", "angle": -36},
    {"page": "Plant Information", "key": "pv_nav_info", "short": "Profiles", "angle": 0},
    {"page": "Global Plant Search", "key": "pv_nav_search", "short": "Search", "angle": 36},
    {"page": "About Project", "key": "pv_nav_about", "short": "About", "angle": 72},
]


def navigate_to(page_name: str) -> None:
    """Queue a programmatic navigation jump for the next rerun."""
    if page_name in PAGES:
        st.session_state["pv_active_page"] = page_name


def _polar_point(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def _build_radial_fan_svg(active_page: str) -> str:
    """Build the 5-sector semicircular SVG fan anchored on the left edge (origin 0, 210)."""
    cx, cy = 0.0, 210.0
    r_in, r_out = 46.0, 202.0
    sector_edges = [-90.0, -54.0, -18.0, 18.0, 54.0, 90.0]

    paths = []
    for idx, item in enumerate(NAV_ITEMS):
        a0 = sector_edges[idx]
        a1 = sector_edges[idx + 1]
        x0_out, y0_out = _polar_point(cx, cy, r_out, a0)
        x1_out, y1_out = _polar_point(cx, cy, r_out, a1)
        x1_in, y1_in = _polar_point(cx, cy, r_in, a1)
        x0_in, y0_in = _polar_point(cx, cy, r_in, a0)
        d = (
            f"M {x0_in:.2f} {y0_in:.2f} "
            f"L {x0_out:.2f} {y0_out:.2f} "
            f"A {r_out:.1f} {r_out:.1f} 0 0 1 {x1_out:.2f} {y1_out:.2f} "
            f"L {x1_in:.2f} {y1_in:.2f} "
            f"A {r_in:.1f} {r_in:.1f} 0 0 0 {x0_in:.2f} {y0_in:.2f} Z"
        )
        is_active = item["page"] == active_page
        fill = "#EAF4ED" if is_active else "#FFFFFF"
        stroke = "#2E7D4F" if is_active else "#DCE8DF"
        sw = "2" if is_active else "1.2"
        paths.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" />')

    # Subtle outer botanical arc rim
    x_top, y_top = _polar_point(cx, cy, r_out, -90.0)
    x_bot, y_bot = _polar_point(cx, cy, r_out, 90.0)
    rim = (
        f'<path d="M {x_top:.2f} {y_top:.2f} '
        f'A {r_out:.1f} {r_out:.1f} 0 0 1 {x_bot:.2f} {y_bot:.2f}" '
        'fill="none" stroke="#8AC09C" stroke-width="2" />'
    )
    return (
        '<svg class="pv-radial-fan-svg" viewBox="0 0 214 420" '
        'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        + "".join(paths)
        + rim
        + "</svg>"
    )


def render_radial_nav() -> str:
    """Render the fixed left-edge semicircular radial menu and return the active page."""
    if "pv_active_page" not in st.session_state or st.session_state["pv_active_page"] not in PAGES:
        st.session_state["pv_active_page"] = "Home"

    active_page = st.session_state["pv_active_page"]
    fan_svg = _build_radial_fan_svg(active_page)

    with st.container(key="pv_radial_nav"):
        st.markdown(
            f"""
            <div class="pv-radial-active-marker" data-active-page="{html.escape(active_page)}" style="display:none;"></div>
            {fan_svg}
            <div role="button" tabindex="0" class="pv-radial-trigger" aria-label="Toggle Navigation Menu"
                 aria-expanded="false" title="Open PhytoVision Navigation">
                <svg class="pv-trigger-icon pv-icon-open" viewBox="0 0 24 24" width="20" height="20"
                     fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="10"></circle>
                    <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"></polygon>
                </svg>
                <svg class="pv-trigger-icon pv-icon-close" viewBox="0 0 24 24" width="20" height="20"
                     fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="18" y1="6" x2="6" y2="18"></line>
                    <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Five distinct native Streamlit radial slice buttons
        for item in NAV_ITEMS:
            is_active = item["page"] == active_page
            btn_type = "primary" if is_active else "secondary"
            if st.button(
                item["page"],
                key=item["key"],
                type=btn_type,
                help=f"{item['page']}{' (Active)' if is_active else ''}",
            ):
                if st.session_state.get("pv_active_page") != item["page"]:
                    st.session_state["pv_active_page"] = item["page"]
                st.rerun()

    # Delegated interaction listener on parent document: trigger toggle + outside-click close + tooltips
    components.html(
        """
        <script>
        (function () {
            const pWin = window.parent;
            const pDoc = pWin.document;

            function syncActiveAttrs() {
                const nav = pDoc.querySelector('.st-key-pv_radial_nav');
                if (!nav) return;
                const marker = nav.querySelector('.pv-radial-active-marker');
                const activeName = marker ? marker.getAttribute('data-active-page') : '';
                const map = {
                    'pv_nav_home': 'Home',
                    'pv_nav_identify': 'Identify Plant',
                    'pv_nav_info': 'Plant Information',
                    'pv_nav_search': 'Global Plant Search',
                    'pv_nav_about': 'About Project',
                };
                Object.entries(map).forEach(([k, label]) => {
                    const wrap = nav.querySelector('.st-key-' + k);
                    if (!wrap) return;
                    const btn = wrap.querySelector('button');
                    if (btn) {
                        btn.setAttribute('data-label', label);
                        btn.setAttribute('aria-label', label);
                        btn.setAttribute('title', label);
                    }
                    if (label === activeName) {
                        wrap.classList.add('pv-slice-active');
                    } else {
                        wrap.classList.remove('pv-slice-active');
                    }
                });
            }

            syncActiveAttrs();

            if (!pWin.__pvRadialControllerBound) {
                pWin.__pvRadialControllerBound = true;
                pDoc.addEventListener('click', function (ev) {
                    const nav = pDoc.querySelector('.st-key-pv_radial_nav');
                    if (!nav) return;

                    const trig = ev.target.closest('.pv-radial-trigger');
                    if (trig && nav.contains(trig)) {
                        ev.preventDefault();
                        ev.stopPropagation();
                        const isOpen = nav.classList.toggle('pv-radial-open');
                        trig.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
                        return;
                    }

                    const backdrop = ev.target.closest('.pv-radial-backdrop');
                    if (backdrop) {
                        nav.classList.remove('pv-radial-open');
                        const tBtn = nav.querySelector('.pv-radial-trigger');
                        if (tBtn) tBtn.setAttribute('aria-expanded', 'false');
                        return;
                    }

                    const sliceBtn = ev.target.closest('.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button');
                    if (sliceBtn) {
                        nav.classList.remove('pv-radial-open');
                        const tBtn = nav.querySelector('.pv-radial-trigger');
                        if (tBtn) tBtn.setAttribute('aria-expanded', 'false');
                        return;
                    }

                    if (nav.classList.contains('pv-radial-open') && !nav.contains(ev.target)) {
                        nav.classList.remove('pv-radial-open');
                        const tBtn = nav.querySelector('.pv-radial-trigger');
                        if (tBtn) tBtn.setAttribute('aria-expanded', 'false');
                    }
                }, true);

                // Keep active attributes synced across Streamlit reruns
                const obs = new MutationObserver(syncActiveAttrs);
                obs.observe(pDoc.body, { childList: true, subtree: true });
            }
        })();
        </script>
        """,
        height=0,
        width=0,
    )

    return active_page
