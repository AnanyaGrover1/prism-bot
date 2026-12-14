"""Shared pieces for Demo mode and for friendly error messages."""

import json
import os

import streamlit as st

import llm

DEMO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "demo_comparisons.json")
DEMO_PAGE = "pages/2_🧪_Demo_Mode.py"


@st.cache_data(show_spinner=False)
def load_demo():
    try:
        with open(DEMO_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"thesis": [], "live": []}


def demo_link(label="See saved comparisons in Demo mode"):
    st.page_link(DEMO_PAGE, label=label, icon="🧪")


def show_llm_error(error):
    """Show an LLMError to the user, with a way into Demo mode."""
    if isinstance(error, llm.LLMRateLimited):
        st.warning(f"⏳ {error}")
    elif isinstance(error, llm.LLMNotConfigured):
        st.info(f"🔑 {error}")
    else:
        st.error(str(error))
    demo_link()


def setup_banner():
    """A short note at the top of each page when live mode is off."""
    if not llm.is_configured():
        st.info("Live comparisons are off because no AI key is set. "
                "Demo mode shows real saved comparisons.")
        demo_link()


def model_caption():
    if llm.is_configured():
        st.caption(f"Live comparisons use `{llm.model_label()}` on a free tier. "
                   "The thesis results used GPT-4.")
