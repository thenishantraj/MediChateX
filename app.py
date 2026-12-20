"""
MediChateX — AI Healthcare Assistant & Medical Document Platform
"""

import streamlit as st

from core.clinical_llm import get_llm_client
from ui.landing import render_landing_page
from ui.theme import get_clinical_css
from ui.workspace import render_workspace

st.set_page_config(
    page_title="MediChateX | AI Healthcare Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

_DEFAULTS = {
    "view": "Landing",
    "ui_theme": "Light",
    "triage_result": None,
    "report_result": None,
    "med_result": None,
    "mc_chat": [],
}
for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

st.markdown(get_clinical_css(st.session_state.ui_theme), unsafe_allow_html=True)

try:
    llm_client = get_llm_client()
    if st.session_state.view == "Landing":
        render_landing_page()
    else:
        render_workspace(llm_client)
except Exception as exc:
    st.error(f"Application Error: {exc}")
    st.exception(exc)

st.markdown(
    '<div class="mc-disclaimer">⚕️ <strong>Medical Disclaimer:</strong> MediChateX provides educational health information only and is not a substitute for professional medical advice, diagnosis, or emergency care. • Developed by Nishant Raj</div>',
    unsafe_allow_html=True,
)
