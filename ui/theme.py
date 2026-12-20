"""
Distinct Clinical SaaS Light & Dark Theme CSS for MediChateX.
Palette: Clinical Teal (#0D9488), Emerald (#10B981), Slate (#0F172A / #F8FAFC).
"""


def get_clinical_css(theme: str = "Light") -> str:
    dark = theme == "Dark"
    bg = "#071318" if dark else "#F4FBF9"
    surface = "#0D1F26" if dark else "#FFFFFF"
    surface_alt = "#132A33" if dark else "#ECFEFF"
    text = "#F0FDFA" if dark else "#0F172A"
    muted = "#99B8BF" if dark else "#475569"
    border = "#1B3B44" if dark else "#CCFBF1"
    teal = "#14B8A6" if dark else "#0D9488"

    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, .stApp {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        background-color: {bg};
        color: {text};
    }}

    section[data-testid="stSidebar"],
    [data-testid="collapsedControl"] {{
        display: none !important;
    }}
    header[data-testid="stHeader"] {{
        background: transparent;
    }}

    .block-container {{
        max-width: 1240px;
        padding-top: 1.3rem;
        padding-bottom: 3rem;
    }}

    .mc-topbar {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 14px;
        border-bottom: 1px solid {border};
        margin-bottom: 20px;
    }}
    .mc-brand {{
        display: flex;
        align-items: center;
        gap: 12px;
    }}
    .mc-logo {{
        width: 44px;
        height: 44px;
        border-radius: 12px;
        background: linear-gradient(135deg, #0D9488, #10B981);
        color: #FFFFFF;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.45rem;
    }}
    .mc-title {{
        font-size: 1.35rem;
        font-weight: 800;
        color: {text};
        line-height: 1.1;
    }}
    .mc-sub {{
        font-size: 0.8rem;
        color: {muted};
    }}

    /* Clinical Hero */
    .mc-hero {{
        background: linear-gradient(135deg, rgba(13, 148, 136, 0.14) 0%, rgba(16, 185, 129, 0.10) 100%);
        border: 1px solid {border};
        border-left: 6px solid {teal};
        border-radius: 18px;
        padding: 34px 32px;
        margin-bottom: 20px;
    }}
    .mc-pill {{
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 700;
        background: {surface_alt};
        border: 1px solid {border};
        color: {teal};
        margin-bottom: 10px;
    }}
    .mc-hero h1 {{
        margin: 0 0 10px 0;
        font-size: 2.25rem;
        font-weight: 800;
        color: {text};
        line-height: 1.2;
    }}
    .mc-hero p {{
        margin: 0;
        font-size: 1rem;
        color: {muted};
        max-width: 780px;
        line-height: 1.6;
    }}

    .mc-card {{
        background: {surface};
        border: 1px solid {border};
        border-radius: 16px;
        padding: 20px 22px;
        margin-bottom: 14px;
    }}
    .mc-card h4 {{
        margin: 0 0 6px 0;
        font-size: 1.05rem;
        font-weight: 700;
        color: {text};
    }}
    .mc-card p {{
        margin: 0;
        font-size: 0.9rem;
        color: {muted};
        line-height: 1.5;
    }}

    /* Severity Badges */
    .sev-low {{ background: rgba(16, 185, 129, 0.15); border-left: 5px solid #10B981; padding: 14px 18px; border-radius: 12px; }}
    .sev-mod {{ background: rgba(245, 158, 11, 0.15); border-left: 5px solid #F59E0B; padding: 14px 18px; border-radius: 12px; }}
    .sev-high {{ background: rgba(249, 115, 22, 0.16); border-left: 5px solid #F97316; padding: 14px 18px; border-radius: 12px; }}
    .sev-emerg {{ background: rgba(239, 68, 68, 0.18); border-left: 5px solid #EF4444; padding: 14px 18px; border-radius: 12px; }}

    [data-testid="stChatMessage"] {{
        background: {surface};
        border: 1px solid {border};
        border-radius: 14px;
        padding: 12px 16px;
        margin-bottom: 10px;
    }}

    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {{
        background-color: {surface} !important;
        color: {text} !important;
        border-color: {border} !important;
    }}

    .mc-disclaimer {{
        margin-top: 28px;
        padding: 12px 16px;
        border-radius: 12px;
        background: {surface_alt};
        border: 1px solid {border};
        font-size: 0.82rem;
        color: {muted};
        text-align: center;
    }}
    </style>
    """
