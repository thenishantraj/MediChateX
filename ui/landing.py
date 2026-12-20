"""
Distinct Clinical SaaS Landing Page for MediChateX.
"""

import streamlit as st


def render_clinical_topbar(show_home_btn: bool = False) -> None:
    c1, c2, c3 = st.columns([3.5, 0.8, 1.1])
    with c1:
        st.markdown(
            """
            <div class="mc-topbar">
                <div class="mc-brand">
                    <div class="mc-logo">🩺</div>
                    <div>
                        <div class="mc-title">MediChateX</div>
                        <div class="mc-sub">AI Healthcare Assistant & Clinical Document Platform</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        is_dark = st.session_state.get("ui_theme", "Light") == "Dark"
        if st.button("☀️ Light" if is_dark else "🌙 Dark", key="mc_theme_btn", use_container_width=True):
            st.session_state.ui_theme = "Light" if is_dark else "Dark"
            st.rerun()
    with c3:
        if show_home_btn:
            if st.button("🏠 Overview", key="mc_home_btn", use_container_width=True):
                st.session_state.view = "Landing"
                st.rerun()
        else:
            if st.button("🚀 Open Workspace", key="mc_top_launch", type="primary", use_container_width=True):
                st.session_state.view = "Workspace"
                st.rerun()


def render_landing_page() -> None:
    render_clinical_topbar(show_home_btn=False)

    st.markdown(
        """
        <div class="mc-hero">
            <span class="mc-pill">🛡️ CLINICAL SAFETY FIRST • EVIDENCE-INFORMED AI</span>
            <h1>Your 24/7 AI Health Triage, Report Explainer & Medicine Safety Companion</h1>
            <p>
                MediChateX helps patients and caregivers check symptom urgency, decode complex lab reports & prescriptions
                in plain English/Hindi, verify medicine interactions, and export structured health summaries in one click.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns(3)
    if cta1.button("🩺 Start Symptom Health Check", type="primary", use_container_width=True):
        st.session_state.active_tool = 0
        st.session_state.view = "Workspace"
        st.rerun()
    if cta2.button("📄 Analyze Lab Report / Rx", use_container_width=True):
        st.session_state.active_tool = 1
        st.session_state.view = "Workspace"
        st.rerun()
    if cta3.button("💬 Launch Medical ChatBot", use_container_width=True):
        st.session_state.active_tool = 3
        st.session_state.view = "Workspace"
        st.rerun()

    st.markdown("### 🏥 Clinical Modules Included")
    r1 = st.columns(3)
    r1[0].markdown('<div class="mc-card"><h4>🩺 Symptom Triage</h4><p>Real-time severity grading (Low to Emergency), likely causes, safe home care & doctor red flags.</p></div>', unsafe_allow_html=True)
    r1[1].markdown('<div class="mc-card"><h4>📄 Report & Rx Decoder</h4><p>Upload PDF, Image, or text lab reports to spot Normal vs. Abnormal values clearly.</p></div>', unsafe_allow_html=True)
    r1[2].markdown('<div class="mc-card"><h4>💊 Drug Interaction Guard</h4><p>Check medicine uses, side effects, precautions, and multi-drug interaction risks.</p></div>', unsafe_allow_html=True)

    r2 = st.columns(2)
    r2[0].markdown('<div class="mc-card"><h4>💬 Multi-Turn Medical ChatBot</h4><p>Context-aware clinical Q&A with quick starter prompts and safety disclaimers.</p></div>', unsafe_allow_html=True)
    r2[1].markdown('<div class="mc-card"><h4>📥 1-Click Health Summary Export</h4><p>Download your triage assessment, report breakdown, and chat notes as PDF or Markdown.</p></div>', unsafe_allow_html=True)
