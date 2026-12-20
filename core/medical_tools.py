"""
Functional Clinical Engines for MediChateX:
  1. Symptom Checker & Smart Triage (Low / Moderate / High / Emergency Warning)
  2. Medical Report & Prescription Analyzer (PDF / Image / Text)
  3. Medicine Information & Drug Interaction Checker
  4. In-Built Multi-Turn Medical Chatbot
  5. 1-Click PDF & Markdown Health Report Exporter
"""

import io
import json
from typing import Any, Dict, List, Optional

from PIL import Image
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer

from core.clinical_llm import clean_json_text, generate_clinical_response

EMERGENCY_KEYWORDS = {
    "chest pain", "shortness of breath", "difficulty breathing", "unconscious",
    "seizure", "stroke", "severe bleeding", "paralysis", "slurred speech",
    "suicidal", "anaphylaxis", "crushing chest", "bluish lips",
}

HIGH_KEYWORDS = {
    "high fever", "103", "104", "persistent vomiting", "blood in stool",
    "blood in urine", "severe abdominal", "blurry vision", "fainting",
    "palpitations", "wheezing",
}

KNOWN_INTERACTIONS = [
    ({"aspirin", "ibuprofen", "naproxen", "diclofenac", "warfarin", "clopidogrel"}, "High",
     "Combining NSAIDs (Ibuprofen/Aspirin/Diclofenac) with blood thinners or multiple NSAIDs significantly increases gastrointestinal bleeding risk."),
    ({"paracetamol", "acetaminophen", "alcohol"}, "High",
     "Combining Paracetamol/Acetaminophen with regular alcohol or other acetaminophen-containing drugs increases risk of severe liver toxicity."),
    ({"metformin", "contrast", "furosemide"}, "Moderate",
     "Metformin with iodinated contrast dye or loop diuretics requires kidney function monitoring to avoid lactic acidosis."),
    ({"azithromycin", "ciprofloxacin", "amiodarone", "ondansetron"}, "Moderate",
     "Combined QT-prolonging medications may increase risk of irregular heart rhythm; consult a physician."),
    ({"atorvastatin", "rosuvastatin", "clarithromycin", "erythromycin"}, "Moderate",
     "Macrolide antibiotics can raise statin blood levels and increase muscle ache/myopathy risk."),
    ({"lisinopril", "enalapril", "losartan", "spironolactone", "potassium"}, "Moderate",
     "ACE inhibitors/ARBs combined with potassium-sparing diuretics or supplements can elevate blood potassium (hyperkalemia)."),
]


def analyze_symptoms(
    client: Optional[Any],
    symptoms_text: str,
    age: int,
    gender: str,
    duration_days: int,
    language: str = "English",
) -> Dict[str, Any]:
    """Perform clinical symptom triage with structured LLM + emergency rule-guard."""
    lower = symptoms_text.lower()
    rule_severity = "Low"
    if any(k in lower for k in EMERGENCY_KEYWORDS):
        rule_severity = "Emergency Warning"
    elif any(k in lower for k in HIGH_KEYWORDS) or duration_days >= 7:
        rule_severity = "High"
    elif len(symptoms_text.split()) >= 5 or duration_days >= 3:
        rule_severity = "Moderate"

    prompt = f"""You are a Clinical Triage Assistant. Analyze these patient symptoms safely and clearly in {language}.
Patient: Age {age}, Gender {gender}, Duration {duration_days} days.
Symptoms: {symptoms_text}

Return ONLY valid JSON:
{{
  "severity": "Low | Moderate | High | Emergency Warning",
  "summary": "2-sentence empathetic clinical overview",
  "possible_causes": ["Cause 1", "Cause 2", "Cause 3"],
  "home_care": ["Safe supportive care tip 1", "Tip 2", "Tip 3"],
  "when_to_see_doctor": ["Red flag 1", "Red flag 2", "Red flag 3"]
}}"""

    raw = generate_clinical_response(client, prompt, temperature=0.2, response_mime_type="application/json")
    if raw:
        try:
            data = json.loads(clean_json_text(raw))
            if rule_severity == "Emergency Warning":
                data["severity"] = "Emergency Warning"
            return data
        except Exception:
            pass

    return {
        "severity": rule_severity,
        "summary": (
            f"Based on your reported symptoms ({symptoms_text[:120]}), this is assessed as **{rule_severity}** priority. "
            "If symptoms worsen rapidly or you feel unsafe, seek immediate in-person medical care."
        ),
        "possible_causes": [
            "Viral or bacterial upper respiratory / systemic infection",
            "Inflammatory response, dehydration, or fatigue",
            "Lifestyle, dietary, or stress-related trigger (requires clinical exam to confirm)",
        ],
        "home_care": [
            "Stay well hydrated with water or oral rehydration fluids.",
            "Rest adequately and avoid strenuous physical exertion.",
            "Monitor temperature and symptom progression every 6 hours.",
        ],
        "when_to_see_doctor": [
            "Chest pain, shortness of breath, confusion, or fainting (call emergency services immediately).",
            "Fever above 102°F (38.9°C) lasting more than 48 hours.",
            "Symptoms that persist beyond 5–7 days or steadily worsen.",
        ],
    }


def extract_text_from_report_file(uploaded_file: Any) -> Dict[str, Any]:
    """Extract text or PIL Image from uploaded PDF, TXT, or Image report."""
    name = uploaded_file.name.lower()
    raw_bytes = uploaded_file.read()
    if name.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            text = "\n".join((p.extract_text() or "") for p in reader.pages).strip()
            return {"type": "text", "text": text, "image": None}
        except Exception as exc:
            return {"type": "error", "text": f"Could not read PDF: {exc}", "image": None}
    if name.endswith(".txt"):
        return {"type": "text", "text": raw_bytes.decode("utf-8", errors="ignore"), "image": None}
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        return {"type": "image", "text": "", "image": img}
    except Exception as exc:
        return {"type": "error", "text": f"Could not open image: {exc}", "image": None}


def analyze_medical_report(
    client: Optional[Any],
    text_content: str = "",
    image_obj: Optional[Image.Image] = None,
    language: str = "English + Simple Hindi",
) -> Dict[str, Any]:
    """Analyze lab report or prescription and highlight normal vs abnormal findings."""
    prompt = f"""You are a Medical Report & Prescription Explainer. Explain clearly in {language}.
Analyze the provided report/prescription and return ONLY valid JSON:
{{
  "overview": "Clear patient-friendly summary",
  "findings": [
    {{"parameter": "Test or Medicine Name", "value": "Observed Value / Dosage", "status": "Normal | Abnormal | Info", "meaning": "Simple explanation"}}
  ],
  "next_steps": ["Actionable follow-up question for your doctor 1", "Step 2"]
}}"""

    contents: Any = [prompt, f"Report Text:\n{text_content[:12000]}"] if image_obj is None else [prompt, image_obj]
    raw = generate_clinical_response(client, contents, temperature=0.15, response_mime_type="application/json")
    if raw:
        try:
            return json.loads(clean_json_text(raw))
        except Exception:
            pass

    lines = [ln.strip() for ln in text_content.splitlines() if ln.strip()][:8]
    findings = [
        {"parameter": f"Line {i + 1}", "value": ln[:60], "status": "Info", "meaning": "Extracted directly from uploaded report text."}
        for i, ln in enumerate(lines)
    ] or [{"parameter": "Uploaded File", "value": "Processed", "status": "Info", "meaning": "Configure an active API key in Secrets for deep clinical interpretation."}]

    return {
        "overview": "Structured extraction complete. Review the extracted lines below and consult your physician for clinical diagnosis.",
        "findings": findings,
        "next_steps": [
            "Share abnormal lab ranges with your primary care physician.",
            "Verify prescribed dosages and timing with a licensed pharmacist.",
        ],
    }


def check_medicine_and_interactions(
    client: Optional[Any],
    medicines: List[str],
    language: str = "English",
) -> Dict[str, Any]:
    """Analyze medicine usage, side effects, precautions, and pairwise interactions."""
    clean_meds = [m.strip() for m in medicines if m.strip()]
    med_lower_set = {m.lower() for m in clean_meds}

    detected_rules = []
    for pair_set, sev, msg in KNOWN_INTERACTIONS:
        matched = [m for m in med_lower_set if any(p in m for p in pair_set)]
        if len(matched) >= 2:
            detected_rules.append({"pair": " + ".join(matched), "severity": sev, "warning": msg})

    prompt = f"""You are a Clinical Pharmacology Assistant. Explain these medicines safely in {language}: {', '.join(clean_meds)}.
Return ONLY valid JSON:
{{
  "medicines": [
    {{
      "name": "Medicine Name",
      "purpose": "Common clinical use",
      "dosage_basics": "General adult guidance (remind to follow doctor's Rx)",
      "side_effects": ["Side effect 1", "Side effect 2"],
      "precautions": "Key safety warning"
    }}
  ],
  "interactions": [
    {{"pair": "Drug A + Drug B", "severity": "Low | Moderate | High", "warning": "Interaction explanation"}}
  ]
}}"""

    raw = generate_clinical_response(client, prompt, temperature=0.15, response_mime_type="application/json")
    if raw:
        try:
            parsed = json.loads(clean_json_text(raw))
            if detected_rules and not parsed.get("interactions"):
                parsed["interactions"] = detected_rules
            return parsed
        except Exception:
            pass

    return {
        "medicines": [
            {
                "name": m,
                "purpose": "Verify indication against your doctor's prescription.",
                "dosage_basics": "Take strictly as prescribed; do not exceed recommended daily dose.",
                "side_effects": ["Mild nausea or stomach upset", "Drowsiness or dizziness (varies by class)"],
                "precautions": "Inform your doctor of allergies, pregnancy, kidney, or liver conditions.",
            }
            for m in clean_meds
        ],
        "interactions": detected_rules or [
            {"pair": " + ".join(clean_meds) if len(clean_meds) > 1 else "Single Medicine", "severity": "Low", "warning": "No major classic interaction flagged in offline rule check; always verify with a pharmacist."}
        ],
    }


def run_medical_chat(
    client: Optional[Any],
    user_message: str,
    chat_history: List[Dict[str, str]],
    language: str = "English",
) -> str:
    """Multi-turn clinical chatbot with safe medical disclaimer."""
    history_ctx = "\n".join(f"{m['role'].upper()}: {m['content'][:350]}" for m in chat_history[-6:])
    prompt = f"""You are MediChateX, a calm, empathetic, evidence-informed AI Healthcare Assistant.
Respond in {language}. Provide clear, structured educational guidance, highlight red-flag symptoms when relevant,
and never claim to replace a licensed doctor.

Recent Conversation:
{history_ctx}

User Question: {user_message}"""

    reply = generate_clinical_response(client, prompt, temperature=0.25)
    if reply:
        return reply
    return (
        "I am currently operating in offline clinical safety mode because the GenAI service is not connected. "
        "For urgent symptoms (chest pain, breathing trouble, high fever), please seek immediate medical attention. "
        "Once your `GEMINI_API_KEY` is configured in Streamlit Secrets, full conversational medical Q&A will activate automatically."
    )


def export_health_summary_pdf(title: str, sections: Dict[str, str]) -> bytes:
    """Compile clinical triage, report summary, and chat takeaways into a downloadable PDF."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=40, bottomMargin=36)
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=18, textColor=colors.HexColor("#0F766E"), spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, textColor=colors.HexColor("#0D9488"), spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14, textColor=colors.HexColor("#0F172A"), spaceAfter=8)
    disc = ParagraphStyle("Disc", parent=styles["Normal"], fontSize=8.5, textColor=colors.HexColor("#64748B"), spaceBefore=10)

    story: List[Any] = [
        Paragraph(f"MediChateX — {title}", h1),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#99F6E4")),
        Spacer(1, 10),
    ]
    for sec_title, sec_body in sections.items():
        if not sec_body.strip():
            continue
        safe = sec_body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
        story.append(Paragraph(sec_title, h2))
        story.append(Paragraph(safe[:4000], body))

    story.append(
        Paragraph(
            "Medical Disclaimer: This summary is for informational & educational support only and does not constitute a formal medical diagnosis.",
            disc,
        )
    )
    doc.build(story)
    buf.seek(0)
    return buf.getvalue()
