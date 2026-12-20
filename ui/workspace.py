"""
100% Functional 5-Module Clinical Workspace for MediChateX.
"""

from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st

from core.medical_tools import (
    analyze_medical_report,
    analyze_symptoms,
    check_medicine_and_interactions,
    export_health_summary_pdf,
    extract_text_from_report_file,
    run_medical_chat,
)
from ui.landing import render_clinical_topbar


def render_workspace(llm_client: Any) -> None:
    render_clinical_topbar(show_home_btn=True)

    if llm_client is None:
        st.info("ℹ️ Running in **Offline Clinical Safety Mode**. Add `GEMINI_API_KEY` in Streamlit Secrets for live GenAI reasoning.")

    tabs = st.tabs([
        "🩺 Symptom Triage",
        "📄 Report & Rx Analyzer",
        "💊 Medicine & Interactions",
        "💬 Medical ChatBot",
        "📥 Export Health Summary",
    ])

    with tabs[0]:
        _render_symptom_triage(llm_client)
    with tabs[1]:
        _render_report_analyzer(llm_client)
    with tabs[2]:
        _render_medicine_checker(llm_client)
    with tabs[3]:
        _render_medical_chatbot(llm_client)
    with tabs[4]:
        _render_export_tab()


def _render_symptom_triage(llm_client: Any) -> None:
    st.subheader("🩺 Symptom Checker & Smart Triage")
    with st.form("mc_symptom_form"):
        c1, c2, c3, c4 = st.columns(4)
        age = c1.number_input("Age", min_value=1, max_value=110, value=24)
        gender = c2.selectbox("Gender", ["Male", "Female", "Other"])
        duration = c3.number_input("Duration (Days)", min_value=1, max_value=90, value=2)
        lang = c4.selectbox("Language", ["English", "English + Simple Hindi"])
        symptoms = st.text_area(
            "Describe your symptoms clearly",
            placeholder="e.g., Persistent dry cough, mild fever 100.4°F, and body ache since 2 days...",
            height=95,
        )
        submitted = st.form_submit_button("🔍 Run Clinical Triage", type="primary", use_container_width=True)

    if submitted:
        if not symptoms.strip():
            st.warning("Please enter your symptoms before running triage.")
        else:
            with st.spinner("Evaluating symptom severity and clinical guidance..."):
                res = analyze_symptoms(llm_client, symptoms.strip(), int(age), gender, int(duration), lang)
                st.session_state.triage_result = res

    res = st.session_state.get("triage_result")
    if not res:
        return

    sev = res.get("severity", "Moderate")
    sev_cls = "sev-low"
    if "Emergency" in sev:
        sev_cls = "sev-emerg"
    elif "High" in sev:
        sev_cls = "sev-high"
    elif "Moderate" in sev:
        sev_cls = "sev-mod"

    st.markdown(f'<div class="{sev_cls}"><strong>Triage Priority: {sev}</strong><br>{res.get("summary", "")}</div>', unsafe_allow_html=True)
    st.markdown("")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown("**🔎 Possible Causes**")
        for item in res.get("possible_causes", []):
            st.write(f"• {item}")
    with col_b:
        st.markdown("**🏡 Safe Home-Care Tips**")
        for item in res.get("home_care", []):
            st.write(f"• {item}")
    with col_c:
        st.markdown("**🚨 When to See a Doctor**")
        for item in res.get("when_to_see_doctor", []):
            st.write(f"• {item}")


def _render_report_analyzer(llm_client: Any) -> None:
    st.subheader("📄 Medical Report & Prescription Analyzer")
    c1, c2 = st.columns([2, 1])
    uploaded = c1.file_uploader("Upload Lab Report or Prescription (PDF, PNG/JPG, TXT)", type=["pdf", "png", "jpg", "jpeg", "txt"])
    lang = c2.selectbox("Explanation Language", ["English + Simple Hindi", "English"], key="rep_lang")
    pasted = st.text_area("Or paste lab report / prescription text directly", height=100, placeholder="e.g., Hemoglobin: 10.2 g/dL, HbA1c: 6.8%, Vitamin D: 14 ng/mL...")

    if st.button("🔬 Analyze Report / Prescription", type="primary", use_container_width=True):
        text_input = pasted.strip()
        img_obj = None
        if uploaded is not None:
            parsed = extract_text_from_report_file(uploaded)
            if parsed["type"] == "error":
                st.error(parsed["text"])
                return
            text_input = parsed["text"] or text_input
            img_obj = parsed["image"]

        if not text_input and img_obj is None:
            st.warning("Please upload a file or paste report text first.")
            return

        with st.spinner("Decoding clinical values and findings..."):
            st.session_state.report_result = analyze_medical_report(llm_client, text_input, img_obj, lang)

    rep = st.session_state.get("report_result")
    if not rep:
        return

    st.info(rep.get("overview", ""))
    findings = rep.get("findings", [])
    if findings:
        st.dataframe(pd.DataFrame(findings), use_container_width=True, hide_index=True)
    for step in rep.get("next_steps", []):
        st.write(f"➡️ {step}")


def _render_medicine_checker(llm_client: Any) -> None:
    st.subheader("💊 Medicine Info & Drug Interaction Checker")
    meds_input = st.text_input(
        "Enter one or more medicine names (comma-separated)",
        value="Paracetamol 500mg, Ibuprofen 400mg",
        placeholder="e.g., Metformin, Atorvastatin, Aspirin",
    )
    if st.button("🧪 Check Dosage, Side Effects & Interactions", type="primary", use_container_width=True):
        meds = [m.strip() for m in meds_input.split(",") if m.strip()]
        if not meds:
            st.warning("Enter at least one medicine name.")
            return
        with st.spinner("Checking pharmacology and drug interactions..."):
            st.session_state.med_result = check_medicine_and_interactions(llm_client, meds)

    mres = st.session_state.get("med_result")
    if not mres:
        return

    for inter in mres.get("interactions", []):
        sev = inter.get("severity", "Low")
        if sev == "High":
            st.error(f"🚨 **High Interaction ({inter.get('pair')}):** {inter.get('warning')}")
        elif sev == "Moderate":
            st.warning(f"⚠️ **Moderate Interaction ({inter.get('pair')}):** {inter.get('warning')}")
        else:
            st.success(f"✅ **{inter.get('pair')}:** {inter.get('warning')}")

    for med in mres.get("medicines", []):
        with st.expander(f"💊 {med.get('name')}", expanded=True):
            st.write(f"**Use:** {med.get('purpose')}")
            st.write(f"**Dosage Basics:** {med.get('dosage_basics')}")
            st.write(f"**Common Side Effects:** {', '.join(med.get('side_effects', []))}")
            st.write(f"**Precautions:** {med.get('precautions')}")


def _render_medical_chatbot(llm_client: Any) -> None:
    st.subheader("💬 In-Built Medical ChatBot")
    b1, b2 = st.columns([3, 1])
    lang = b1.selectbox("Response Language", ["English", "English + Simple Hindi"], key="chat_lang")
    if b2.button("🧹 Clear Chat", use_container_width=True):
        st.session_state.mc_chat = []
        st.rerun()

    if not st.session_state.mc_chat:
        st.caption("💡 Quick medical starter questions:")
        s1, s2, s3 = st.columns(3)
        starter = None
        if s1.button("🌡️ Safe fever care at home?", use_container_width=True):
            starter = "What is safe home care for mild viral fever and when should I see a doctor?"
        if s2.button("🩸 How to improve low Hemoglobin?", use_container_width=True):
            starter = "What foods and safe habits help improve mild iron-deficiency anemia?"
        if s3.button("💤 Tips for better sleep & stress?", use_container_width=True):
            starter = "Give me evidence-based lifestyle tips for better sleep hygiene and lower stress."
        if starter:
            _append_chat(llm_client, starter, lang)

    for msg in st.session_state.mc_chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            st.caption(msg.get("time", ""))

    if user_q := st.chat_input("Ask any health, symptom, lab value, or medicine question..."):
        _append_chat(llm_client, user_q, lang)


def _append_chat(llm_client: Any, question: str, lang: str) -> None:
    t_now = datetime.now().strftime("%I:%M %p")
    st.session_state.mc_chat.append({"role": "user", "content": question, "time": t_now})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            ans = run_medical_chat(llm_client, question, st.session_state.mc_chat[:-1], lang)
            st.markdown(ans)
            t_rep = datetime.now().strftime("%I:%M %p")
            st.caption(f"MediChateX AI • {t_rep}")
            st.session_state.mc_chat.append({"role": "assistant", "content": ans, "time": t_rep})


def _render_export_tab() -> None:
    st.subheader("📥 1-Click Health Report Export")
    sections = {}
    if st.session_state.get("triage_result"):
        tr = st.session_state.triage_result
        sections["Symptom Triage"] = f"Priority: {tr.get('severity')}\n{tr.get('summary')}\nWhen to see doctor: " + "; ".join(tr.get("when_to_see_doctor", []))
    if st.session_state.get("report_result"):
        rr = st.session_state.report_result
        sections["Medical Report Analysis"] = rr.get("overview", "")
    if st.session_state.get("med_result"):
        mr = st.session_state.med_result
        sections["Medicine & Interactions"] = "\n".join(f"- {i.get('pair')} ({i.get('severity')}): {i.get('warning')}" for i in mr.get("interactions", []))
    if st.session_state.get("mc_chat"):
        sections["Medical Chat Summary"] = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in st.session_state.mc_chat[-8:])

    if not sections:
        st.info("Run any tool (Symptom Triage, Report Analyzer, Medicine Checker, or ChatBot) first to generate an exportable health summary.")
        return

    md_text = "# MediChateX Health Summary\n\n" + "\n\n".join(f"## {k}\n{v}" for k, v in sections.items())
    pdf_bytes = export_health_summary_pdf("Personal Health Summary", sections)

    e1, e2 = st.columns(2)
    e1.download_button("📄 Download Health Summary (.pdf)", data=pdf_bytes, file_name="medichatex_health_summary.pdf", mime="application/pdf", use_container_width=True)
    e2.download_button("📝 Download Summary (.md)", data=md_text, file_name="medichatex_health_summary.md", mime="text/markdown", use_container_width=True)
