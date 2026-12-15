"""
PhytoVision — Global Floating Botanical Chatbot Component
Rendered across every application page (bottom-right launcher + collapsible right-docked drawer).
Scoped inside `.st-key-pv_chatbot` and `.st-key-pv_chatbot_fab` so styles never leak.
"""
from __future__ import annotations

import html
from typing import Optional

import streamlit as st

from services.botanical_chat import answer_botanical_question

_CHAT_STATE_KEY = "pv_chat_state"       # "closed" | "open" | "minimized"
_CHAT_HIST_KEY = "pv_chat_history"
_CHAT_CTX_KEY = "pv_active_plant"


def set_active_plant_context(species_name: Optional[str]) -> None:
    """Update the active plant context passed to the floating botanical assistant."""
    if species_name:
        st.session_state[_CHAT_CTX_KEY] = species_name
    else:
        st.session_state.pop(_CHAT_CTX_KEY, None)


def open_floating_chat() -> None:
    """Open the floating chatbot panel programmatically."""
    st.session_state[_CHAT_STATE_KEY] = "open"


def _ensure_chat_defaults() -> None:
    if _CHAT_STATE_KEY not in st.session_state:
        st.session_state[_CHAT_STATE_KEY] = "closed"
    if _CHAT_HIST_KEY not in st.session_state:
        st.session_state[_CHAT_HIST_KEY] = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I am the **PhytoVision Botanical Assistant**, grounded in our verified "
                    "`plants.json` and cultivar data. Ask about any of the 17 species, fruit varieties, "
                    "cultivation care, or botanical parts."
                ),
            }
        ]


def render_floating_chatbot() -> None:
    """Render the persistent global floating botanical chatbot on the current page."""
    _ensure_chat_defaults()
    chat_state = st.session_state[_CHAT_STATE_KEY]
    active_plant = st.session_state.get(_CHAT_CTX_KEY)

    if chat_state in ("closed", "minimized"):
        label = "💬  Botanical Assistant"
        if chat_state == "minimized" and len(st.session_state[_CHAT_HIST_KEY]) > 1:
            label = "💬  Assistant (Minimized)"
        with st.container(key="pv_chatbot_fab"):
            if st.button(label, key="pv_chat_open_fab", width="stretch"):
                st.session_state[_CHAT_STATE_KEY] = "open"
                st.rerun()
        return

    with st.container(key="pv_chatbot"):
        # ── Compact header bar with accessible Minimize & Close buttons ───────
        with st.container(key="pv_chatbot_header"):
            h_title, h_min, h_close = st.columns([6.0, 1.0, 1.0], gap="small")
            with h_title:
                st.markdown(
                    """
                    <div class="pv-chatbot-header-box">
                        <div class="pv-chatbot-title">🌿 Botanical AI Assistant</div>
                        <div class="pv-chatbot-sub">17-species verified knowledge</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with h_min:
                if st.button("−", key="pv_chat_min_btn", help="Minimize Botanical Assistant"):
                    st.session_state[_CHAT_STATE_KEY] = "minimized"
                    st.rerun()
            with h_close:
                if st.button("✕", key="pv_chat_close_btn", help="Close Botanical Assistant"):
                    st.session_state[_CHAT_STATE_KEY] = "closed"
                    st.rerun()

        # ── Active plant context chip + Reset button ──────────────────────────
        with st.container(key="pv_chatbot_context"):
            ctx_col, clr_col = st.columns([4.2, 1.3], gap="small")
            with ctx_col:
                if active_plant:
                    st.markdown(
                        f'<div class="pv-chatbot-ctx">📍 Context: {html.escape(active_plant)}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        '<div class="pv-chatbot-ctx">🌱 Scope: 17 Supported Species</div>',
                        unsafe_allow_html=True,
                    )
            with clr_col:
                if st.button("Reset", key="pv_chat_clear_btn", help="Clear chat messages"):
                    st.session_state[_CHAT_HIST_KEY] = st.session_state[_CHAT_HIST_KEY][:1]
                    st.rerun()

        # ── Scrollable message history (markdown/code/links styled in .st-key-pv_chatbot) ─
        with st.container(key="pv_chatbot_messages", height=235, border=False):
            for msg in st.session_state[_CHAT_HIST_KEY]:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        # ── Fixed-bottom horizontal input + Send bar ──────────────────────────
        placeholder_txt = (
            f"Ask about {active_plant}..."
            if active_plant
            else "Ask about care, varieties..."
        )
        with st.container(key="pv_chatbot_input_bar"):
            with st.form("pv_floating_chat_form", clear_on_submit=True, border=False):
                in_col, send_col = st.columns([4.0, 1.2], gap="small")
                with in_col:
                    user_msg = st.text_input(
                        "Botanical message",
                        placeholder=placeholder_txt,
                        label_visibility="collapsed",
                        key="pv_floating_chat_text",
                    )
                with send_col:
                    submitted = st.form_submit_button("Send", width="stretch")

        if submitted and user_msg.strip():
            clean_prompt = user_msg.strip()
            st.session_state[_CHAT_HIST_KEY].append({"role": "user", "content": clean_prompt})
            answer, _meta = answer_botanical_question(clean_prompt, active_species=active_plant)
            st.session_state[_CHAT_HIST_KEY].append({"role": "assistant", "content": answer})
            st.rerun()
