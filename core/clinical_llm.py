"""
Safe Clinical LLM Client for MediChateX.
Reads API keys strictly from Streamlit Secrets or environment variables.
Includes automatic model fallback and graceful offline mode.
"""

import os
import re
from typing import Any, Optional

import streamlit as st

try:
    from google import genai
    from google.genai import types
except Exception:
    genai = None
    types = None

LLM_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
)


def resolve_api_key() -> str:
    """Resolve API key from st.secrets or environment without hardcoding."""
    for key_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        try:
            if hasattr(st, "secrets") and key_name in st.secrets:
                val = str(st.secrets[key_name]).strip()
                if val:
                    return val
        except Exception:
            pass
        val = os.environ.get(key_name, "").strip()
        if val:
            return val
    return ""


def get_llm_client() -> Optional[Any]:
    api_key = resolve_api_key()
    if not api_key or genai is None:
        return None
    try:
        return genai.Client(api_key=api_key)
    except Exception:
        return None


def generate_clinical_response(
    client: Optional[Any],
    contents: Any,
    temperature: float = 0.2,
    response_mime_type: Optional[str] = None,
) -> Optional[str]:
    """Invoke LLM with automatic model fallback; returns None if unavailable."""
    if client is None or types is None:
        return None

    cfg_kwargs: dict = {"temperature": temperature}
    if response_mime_type:
        cfg_kwargs["response_mime_type"] = response_mime_type

    for model_name in LLM_MODELS:
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(**cfg_kwargs),
            )
            if getattr(resp, "text", None):
                return resp.text.strip()
        except Exception:
            continue
    return None


def clean_json_text(raw: str) -> str:
    match = re.search(r"```(?:json)?\s*(.*?)\s*```", (raw or "").strip(), re.DOTALL)
    return match.group(1).strip() if match else (raw or "").strip()
