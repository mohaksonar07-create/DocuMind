import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def setting(name: str, default: str = "") -> str:
    """Streamlit secrets (hosted) first, then environment or .env (local)."""
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:  # no secrets file on a local machine
        pass
    return os.getenv(name, default)


def is_demo() -> bool:
    return setting("APP_MODE", "local").lower() == "demo"


def has_key(provider: str) -> bool:
    return bool(setting(f"{provider.upper()}_API_KEY"))


def limits() -> dict:
    """Tighter limits on the public demo to protect the free host."""
    return {"mb": 5, "pages": 100, "docs": 5} if is_demo() else {"mb": 20, "pages": 500, "docs": 100}
