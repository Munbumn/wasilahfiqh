"""
WasilahFiqh — Antarmuka Bergaya Google Gemini × Color Palette UIN Sunan Gunung Djati Bandung.

Fitur UI:
- Palet resmi Logo UIN Sunan Gunung Djati Bandung (#127ec6 Biru, #85c441 Hijau Daun, #928371 Perunggu).
- Tombol Option strip 3 (☰) di sidebar tepat sebelah kanan logo & nama WasilahFiqh.
- Mode Terang & Mode Gelap konsisten menyeluruh (termasuk popover, tombol, dan input bawah).
- Manajemen sesi percakapan: 1 percakapan = 1 entri di "Terbaru" (pesan lanjutan tidak menambah duplikat).
- Role khusus Ustadz (login via ☰) untuk membuka Panel Ustadz (HITL).
- Korpus Fatwa (35 fatwa) & Audit Etika tetap di backend dan dapat ditanyakan langsung di chat.
"""

from html import escape
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional

import requests
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.auth import ustadz_auth
from backend.config import settings
from backend.rag_service import WasilahFiqhService
from backend.schemas import AskRequest

LOGO_PNG_PATH = PROJECT_ROOT / "assets" / "logo_wasilahfiqh.png"


def get_logo_svg(size: int = 30) -> str:
    """Logo sederhana WasilahFiqh (Rub el Hizb × AI Sparkle, Palet UIN Sunan Gunung Djati)."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="{size}" height="{size}" '
        f'style="flex-shrink:0;display:block;" fill="none">'
        '<rect x="13" y="13" width="38" height="38" rx="6" transform="rotate(45 32 32)" fill="#127ec6"/>'
        '<rect x="14" y="14" width="36" height="36" rx="6" fill="#85c441"/>'
        '<path d="M32 19C33.4 26.3 37.7 30.6 45 32C37.7 33.4 33.4 37.7 32 45C30.6 37.7 26.3 33.4 19 32C26.3 30.6 30.6 26.3 32 19Z" fill="#ffffff"/>'
        '<circle cx="32" cy="32" r="2.5" fill="#928371"/>'
        "</svg>"
    )


st.set_page_config(
    page_title="WasilahFiqh — Asisten AI Fikih Terbimbing",
    page_icon=str(LOGO_PNG_PATH) if LOGO_PNG_PATH.exists() else "✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------- STATE INITIALIZATION ----------------
def _init_state() -> None:
    defaults: Dict[str, Any] = {
        "active_page": "chat",
        "active_session_id": None,  # None berarti kanvas percakapan baru kosong
        "pending_prompt": None,
        "ustadz_session": None,
        "user_name_val": "Mahasiswa TI",
        "cache_toggle_val": True,
        "api_url_val": settings.api_base_url,
        "conn_mode_val": "local",
        "dark_mode": False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


_init_state()


# ---------------- DYNAMIC LIGHT / DARK THEME CSS (UIN PALETTE) ----------------
def inject_theme_css(dark_mode: bool) -> None:
    if dark_mode:
        tokens = """
        :root {
            color-scheme: dark !important;
            --primary-color: #3ea0e8 !important;
            --background-color: #111418 !important;
            --secondary-background-color: #161b22 !important;
            --text-color: #edf2f7 !important;
            --bg-main: #111418;
            --bg-header: rgba(17, 20, 24, 0.94);
            --bg-sidebar: #161b22;
            --bg-surface: #1c222b;
            --bg-surface-hover: #25303d;
            --bg-input: #1c222b;
            --bg-bubble: #1d2e16;
            --bg-quote: #171e26;
            --bg-disclaimer: #191f26;
            --border-subtle: #283340;
            --border-strong: #394a5e;
            --border-green: #446b24;
            --text-main: #edf2f7;
            --text-secondary: #c5d1de;
            --text-muted: #9aa8b8;
            --text-bubble: #e3f4cf;
            --uin-blue: #3ea0e8;
            --uin-blue-deep: #7ac2f6;
            --uin-blue-soft: rgba(62, 160, 232, 0.16);
            --uin-green: #96d153;
            --uin-green-deep: #b6e67d;
            --uin-green-soft: rgba(150, 209, 83, 0.16);
            --uin-bronze: #c2b5a4;
            --uin-bronze-soft: rgba(184, 170, 152, 0.16);
            --shadow-soft: 0 4px 18px rgba(0, 0, 0, 0.45);
            --shadow-card: 0 2px 10px rgba(0, 0, 0, 0.30);
            --hero-grad: linear-gradient(78deg, #3ea0e8 0%, #4ec4a8 48%, #96d153 100%);
            --amber-bg: rgba(250, 204, 21, 0.15);
            --amber-txt: #fde047;
            --amber-bd: rgba(250, 204, 21, 0.32);
            --red-bg: rgba(248, 113, 113, 0.16);
            --red-txt: #fca5a5;
            --red-bd: rgba(248, 113, 113, 0.34);
        }
        """
        dark_overrides = """
        /* Sapu bersih seluruh sisa background putih & teks hitam dari base=light Streamlit 1.67 */
        body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"],
        [data-testid="stMainBlockContainer"], [data-testid="stHeader"] {
            background-color: #111418 !important;
            color: #edf2f7 !important;
        }
        .stApp p, .stApp span, .stApp li, .stApp label, .stApp small,
        .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp strong, .stApp b, .stApp em,
        div[data-testid="stCaptionContainer"], div[data-testid="stCaptionContainer"] p,
        div[data-testid="stSpinner"], div[data-testid="stSpinner"] p,
        div[data-testid="stPopoverBody"] p, div[data-testid="stPopoverBody"] span,
        div[data-testid="stPopoverBody"] label, div[data-testid="stPopoverBody"] h4,
        div[data-testid="stPopoverBody"] strong {
            color: #edf2f7 !important;
        }
        /* Kembalikan warna spesifik untuk elemen ber-badge / bubble / hero / caption */
        .gem-hero-greeting { -webkit-text-fill-color: transparent !important; }
        .gem-hero-sub, .gem-meta-strip, .gem-meta-strip span, .gem-disclaimer,
        div[data-testid="stCaptionContainer"] p { color: #9aa8b8 !important; }
        .gem-user-bubble { color: #e3f4cf !important; }
        .pill-green, .pill-green * { color: #b6e67d !important; }
        .pill-blue, .pill-blue * { color: #7ac2f6 !important; }
        .pill-bronze, .pill-bronze *, .gem-recent-label, .gem-suggest-label { color: #c2b5a4 !important; }
        .pill-amber, .pill-amber * { color: #fde047 !important; }
        .pill-red, .pill-red * { color: #fca5a5 !important; }
        .gem-citation-chip { color: #7ac2f6 !important; }
        .gem-ustadz-badge { color: #b6e67d !important; }
        .uin-role-pill { color: #7ac2f6 !important; }
        .uin-role-pill-ustadz { color: #b6e67d !important; }

        /* Semua wrapper BaseWeb Input, Textarea, Selectbox, Popover, Menu */
        div[data-baseweb="input"],
        div[data-baseweb="base-input"],
        div[data-baseweb="textarea"],
        div[data-baseweb="select"],
        div[data-baseweb="select"] > div,
        div[data-baseweb="select"] > div > div,
        div[data-testid="stTextInput"] > div,
        div[data-testid="stTextInput"] > div > div,
        div[data-testid="stTextArea"] > div,
        div[data-testid="stTextArea"] > div > div {
            background-color: #1c222b !important;
            color: #edf2f7 !important;
            border-color: #394a5e !important;
        }
        div[data-baseweb="input"] input,
        div[data-baseweb="textarea"] textarea,
        div[data-baseweb="select"] *,
        div[data-testid="stSelectbox"] * {
            color: #edf2f7 !important;
            -webkit-text-fill-color: #edf2f7 !important;
        }
        div[data-baseweb="input"] input,
        div[data-baseweb="textarea"] textarea {
            background-color: #1c222b !important;
        }
        /* Tombol ikon mata password & panah selectbox */
        div[data-baseweb="input"] button,
        div[data-testid="stTextInput"] button {
            background-color: transparent !important;
            color: #9aa8b8 !important;
            border: none !important;
            box-shadow: none !important;
        }
        div[data-baseweb="input"] button svg,
        div[data-testid="stTextInput"] button svg,
        div[data-baseweb="select"] svg {
            fill: #c5d1de !important;
            color: #c5d1de !important;
        }

        /* Semua Alert / Info / Success / Warning / Error banners (termasuk stAlertContainer) */
        div[data-testid="stAlert"],
        div[data-testid="stAlert"] > div,
        div[data-testid="stAlertContainer"],
        div[data-testid="stNotification"],
        div[role="alert"] {
            background-color: #1c222b !important;
            color: #edf2f7 !important;
            border: 1px solid #394a5e !important;
            border-radius: 12px !important;
        }
        div[data-testid="stAlert"] *,
        div[data-testid="stAlertContainer"] *,
        div[role="alert"] * {
            color: #edf2f7 !important;
        }

        /* Semua tombol agar tidak pernah putih di mode gelap */
        button[data-testid^="stBaseButton"],
        .stButton > button {
            background-color: #1c222b !important;
            color: #edf2f7 !important;
            border-color: #394a5e !important;
        }
        button[data-testid^="stBaseButton"] p,
        .stButton > button p {
            color: #edf2f7 !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
            background-color: transparent !important;
            border-color: transparent !important;
            color: #c5d1de !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p {
            color: #c5d1de !important;
        }
        button[data-testid="stBaseButton-primaryFormSubmit"],
        div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background-color: #127ec6 !important;
            border-color: #127ec6 !important;
            color: #ffffff !important;
        }
        button[data-testid="stBaseButton-primaryFormSubmit"] p,
        div[data-testid="stFormSubmitButton"] > button[kind="primary"] p {
            color: #ffffff !important;
        }

        /* Blockquote & HR */
        blockquote {
            border-left: 3px solid #3ea0e8 !important;
            background-color: #171e26 !important;
            padding: 0.5rem 0.9rem !important;
            border-radius: 0 8px 8px 0 !important;
            color: #c5d1de !important;
        }
        hr { border-color: #283340 !important; }
        """
    else:
        tokens = """
        :root {
            color-scheme: light !important;
            --primary-color: #127ec6 !important;
            --background-color: #ffffff !important;
            --secondary-background-color: #f4f9fd !important;
            --text-color: #1d1916 !important;
            --bg-main: #ffffff;
            --bg-header: rgba(255, 255, 255, 0.92);
            --bg-sidebar: #f4f9fd;
            --bg-surface: #ffffff;
            --bg-surface-hover: #f2f9e9;
            --bg-input: #ffffff;
            --bg-bubble: #eaf6dc;
            --bg-quote: #f8fbfe;
            --bg-disclaimer: #f7f4f0;
            --border-subtle: #d8eaf7;
            --border-strong: #bddbf1;
            --border-green: #c9e5a6;
            --text-main: #1d1916;
            --text-secondary: #43494e;
            --text-muted: #6f6a64;
            --text-bubble: #253d0c;
            --uin-blue: #127ec6;
            --uin-blue-deep: #0b5d94;
            --uin-blue-soft: #eef7fd;
            --uin-green: #85c441;
            --uin-green-deep: #4e8019;
            --uin-green-soft: #f1f9e6;
            --uin-bronze: #8d7f6d;
            --uin-bronze-soft: #f5f1ec;
            --shadow-soft: 0 4px 18px rgba(18, 126, 198, 0.10);
            --shadow-card: 0 2px 8px rgba(18, 126, 198, 0.05);
            --hero-grad: linear-gradient(78deg, #127ec6 0%, #2a9bb5 45%, #85c441 100%);
            --amber-bg: #fef9c3;
            --amber-txt: #854d0e;
            --amber-bd: #fde047;
            --red-bg: #fee2e2;
            --red-txt: #991b1b;
            --red-bd: #fecaca;
        }
        """
        dark_overrides = ""

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap');

        {tokens}
        {dark_overrides}

        /* Base Typography & Canvas */
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
            background-color: var(--bg-main) !important;
            color: var(--text-main) !important;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }}
        h1, h2, h3, h4, .gem-hero-greeting, .uin-brand-name, .gem-ai-name {{
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
        }}
        p, li, div[data-testid="stMarkdownContainer"] {{
            color: var(--text-main);
            line-height: 1.68;
            font-size: 0.945rem;
        }}
        div[data-testid="stMarkdownContainer"] h3 {{
            font-size: 1.08rem !important;
            font-weight: 700 !important;
            margin-top: 0.35rem !important;
            margin-bottom: 0.65rem !important;
            color: var(--text-main) !important;
        }}
        div[data-testid="stMarkdownContainer"] code {{
            background-color: var(--uin-blue-soft) !important;
            color: var(--uin-blue-deep) !important;
            padding: 2px 6px !important;
            border-radius: 6px !important;
            font-size: 0.84em !important;
        }}
        div[data-testid="stMarkdownContainer"] table {{
            width: 100%;
            border-collapse: collapse;
            margin: 0.75rem 0 1rem 0;
            font-size: 0.85rem;
            border-radius: 10px;
            overflow: hidden;
            border: 1px solid var(--border-subtle);
        }}
        div[data-testid="stMarkdownContainer"] th {{
            background-color: var(--uin-blue-soft) !important;
            color: var(--uin-blue-deep) !important;
            font-weight: 600 !important;
            text-align: left;
            padding: 8px 10px !important;
            border-bottom: 1px solid var(--border-subtle) !important;
        }}
        div[data-testid="stMarkdownContainer"] td {{
            padding: 7px 10px !important;
            border-bottom: 1px solid var(--border-subtle) !important;
            color: var(--text-main) !important;
            vertical-align: top;
        }}

        #MainMenu, footer, .stAppDeployButton, div[data-testid="stAppDeployButton"] {{
            display: none !important;
            visibility: hidden !important;
        }}
        header[data-testid="stHeader"] {{
            background: var(--bg-header) !important;
            backdrop-filter: blur(10px);
        }}
        header[data-testid="stHeader"] button {{
            color: var(--text-main) !important;
        }}

        /* Sidebar */
        section[data-testid="stSidebar"] {{
            background-color: var(--bg-sidebar) !important;
            border-right: 1px solid var(--border-subtle) !important;
        }}
        section[data-testid="stSidebar"] .block-container {{
            padding-top: 1.1rem !important;
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
        }}

        /* Tombol Navigasi Sidebar */
        section[data-testid="stSidebar"] .stButton > button {{
            background-color: transparent !important;
            color: var(--text-secondary) !important;
            border: 1px solid transparent !important;
            border-radius: 999px !important;
            padding: 0.52rem 0.92rem !important;
            text-align: left !important;
            justify-content: flex-start !important;
            font-weight: 500 !important;
            font-size: 0.875rem !important;
            min-height: 40px !important;
            transition: all 0.16s ease !important;
        }}
        section[data-testid="stSidebar"] .stButton > button p {{
            color: inherit !important;
            font-size: 0.875rem !important;
        }}
        section[data-testid="stSidebar"] .stButton > button:hover {{
            background-color: var(--uin-blue-soft) !important;
            color: var(--uin-blue-deep) !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
            background-color: var(--bg-surface) !important;
            color: var(--uin-blue-deep) !important;
            border: 1px solid var(--border-strong) !important;
            font-weight: 600 !important;
            box-shadow: var(--shadow-card) !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {{
            background-color: var(--uin-green-soft) !important;
            border-color: var(--border-green) !important;
            color: var(--uin-green-deep) !important;
        }}

        /* FIX DARK MODE: Tombol Option Strip 3 (☰) di Sidebar */
        section[data-testid="stSidebar"] button[data-testid="stPopoverButton"],
        section[data-testid="stSidebar"] [data-testid="stPopover"] button,
        button[data-testid="stPopoverButton"] {{
            background-color: var(--bg-surface) !important;
            color: var(--uin-blue-deep) !important;
            border: 1px solid var(--border-strong) !important;
            border-radius: 10px !important;
            padding: 0 8px !important;
            min-height: 38px !important;
            height: 38px !important;
            box-shadow: var(--shadow-card) !important;
        }}
        button[data-testid="stPopoverButton"] p,
        button[data-testid="stPopoverButton"] span {{
            color: var(--uin-blue-deep) !important;
            font-weight: 700 !important;
            font-size: 1rem !important;
        }}
        button[data-testid="stPopoverButton"] svg {{
            color: var(--uin-blue-deep) !important;
            fill: var(--uin-blue-deep) !important;
        }}
        button[data-testid="stPopoverButton"]:hover {{
            background-color: var(--uin-green-soft) !important;
            border-color: var(--uin-green) !important;
            color: var(--uin-green-deep) !important;
        }}

        /* Popover Body, Selectbox Dropdown & Semua Form Controls */
        div[data-testid="stPopoverBody"],
        div[data-baseweb="popover"] > div,
        div[data-baseweb="menu"],
        ul[role="listbox"] {{
            background-color: var(--bg-surface) !important;
            border: 1px solid var(--border-strong) !important;
            border-radius: 14px !important;
            color: var(--text-main) !important;
            box-shadow: var(--shadow-soft) !important;
        }}
        li[role="option"] {{
            background-color: var(--bg-surface) !important;
            color: var(--text-main) !important;
        }}
        li[role="option"]:hover,
        li[role="option"][aria-selected="true"] {{
            background-color: var(--uin-blue-soft) !important;
            color: var(--uin-blue-deep) !important;
        }}
        div[data-testid="stPopoverBody"] {{
            min-width: 295px !important;
        }}
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea,
        div[data-testid="stSelectbox"] > div > div,
        div[data-baseweb="select"] > div {{
            background-color: var(--bg-input) !important;
            color: var(--text-main) !important;
            border: 1px solid var(--border-strong) !important;
            border-radius: 10px !important;
            font-size: 0.88rem !important;
        }}
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] svg {{
            color: var(--text-main) !important;
            fill: var(--text-main) !important;
        }}
        div[data-testid="stTextInput"] input::placeholder,
        div[data-testid="stTextArea"] textarea::placeholder {{
            color: var(--text-muted) !important;
            -webkit-text-fill-color: var(--text-muted) !important;
            opacity: 1 !important;
        }}
        label[data-testid="stWidgetLabel"] p,
        div[data-testid="stRadio"] label p,
        div[data-testid="stCheckbox"] label p,
        div[data-testid="stToggle"] label p {{
            color: var(--text-main) !important;
            font-size: 0.86rem !important;
            font-weight: 500 !important;
        }}

        /* FIX DARK MODE STREAMLIT 1.67: Semua Tombol di Main Area (section[data-testid="stMain"]) & Popover */
        section[data-testid="stMain"] .stButton > button,
        section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"],
        div[data-testid="stPopoverBody"] .stButton > button,
        div[data-testid="stFormSubmitButton"] > button {{
            background-color: var(--bg-surface) !important;
            color: var(--text-main) !important;
            border: 1px solid var(--border-strong) !important;
            border-radius: 12px !important;
            padding: 0.55rem 0.95rem !important;
            font-size: 0.86rem !important;
            font-weight: 600 !important;
            box-shadow: var(--shadow-card) !important;
            transition: all 0.16s ease !important;
            white-space: normal !important;
            height: auto !important;
        }}
        section[data-testid="stMain"] .stButton > button p,
        section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] p,
        div[data-testid="stPopoverBody"] .stButton > button p,
        div[data-testid="stFormSubmitButton"] > button p {{
            color: inherit !important;
            font-size: 0.86rem !important;
            font-weight: 500 !important;
            white-space: normal !important;
            word-break: break-word !important;
        }}
        section[data-testid="stMain"] .stButton > button:hover,
        section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover,
        div[data-testid="stPopoverBody"] .stButton > button:hover,
        div[data-testid="stFormSubmitButton"] > button:hover {{
            background-color: var(--bg-surface-hover) !important;
            border-color: var(--uin-green) !important;
            color: var(--uin-green-deep) !important;
        }}
        div[data-testid="stFormSubmitButton"] > button[kind="primary"],
        button[data-testid="stBaseButton-primaryFormSubmit"] {{
            background-color: var(--uin-blue) !important;
            color: #ffffff !important;
            border: 1px solid var(--uin-blue) !important;
        }}
        div[data-testid="stFormSubmitButton"] > button[kind="primary"] p,
        button[data-testid="stBaseButton-primaryFormSubmit"] p {{
            color: #ffffff !important;
            font-weight: 600 !important;
        }}

        /* Main Container */
        section[data-testid="stMain"] .block-container {{
            max-width: 880px !important;
            padding-top: 1.25rem !important;
            padding-bottom: 6.8rem !important;
        }}

        /* Top Bar */
        .uin-topbar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 0.85rem;
            margin-bottom: 0.5rem;
            border-bottom: 1px solid var(--border-subtle);
        }}
        .uin-brand-wrap {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .uin-brand-name {{
            font-size: 1.12rem;
            font-weight: 700;
            color: var(--text-main);
            letter-spacing: -0.02em;
        }}
        .uin-brand-sub {{
            font-size: 0.88rem;
            font-weight: 500;
            color: var(--text-muted);
        }}
        .uin-role-pill {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: var(--uin-blue-soft);
            border: 1px solid var(--border-strong);
            color: var(--uin-blue-deep);
            font-size: 0.76rem;
            font-weight: 600;
            padding: 4px 12px;
            border-radius: 999px;
        }}
        .uin-role-pill-ustadz {{
            background: var(--uin-green-soft);
            border-color: var(--border-green);
            color: var(--uin-green-deep);
        }}

        /* Hero Greeting */
        .gem-hero {{
            margin-top: 3.5vh;
            margin-bottom: 1.9rem;
            padding: 0 0.15rem;
        }}
        .gem-hero-greeting {{
            font-size: clamp(2.05rem, 3.8vw, 2.85rem);
            font-weight: 700;
            line-height: 1.16;
            letter-spacing: -0.03em;
            background: var(--hero-grad);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.4rem;
        }}
        .gem-hero-sub {{
            font-size: clamp(1.05rem, 1.8vw, 1.36rem);
            font-weight: 500;
            color: var(--text-muted);
            letter-spacing: -0.015em;
            margin: 0;
        }}

        .gem-suggest-label {{
            font-size: 0.74rem;
            color: var(--uin-bronze);
            text-transform: uppercase;
            letter-spacing: 0.07em;
            margin-bottom: 0.65rem;
            font-weight: 700;
        }}

        /* Suggestion Cards (Streamlit 1.67 stColumn) */
        section[data-testid="stMain"] div[data-testid="stColumn"] .stButton > button {{
            background-color: var(--bg-surface) !important;
            color: var(--text-main) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: 16px !important;
            padding: 0.9rem 1rem !important;
            min-height: 86px !important;
            text-align: left !important;
            justify-content: flex-start !important;
            align-items: flex-start !important;
            font-weight: 500 !important;
            line-height: 1.44 !important;
            white-space: normal !important;
        }}
        section[data-testid="stMain"] div[data-testid="stColumn"] .stButton > button:hover {{
            background-color: var(--bg-surface-hover) !important;
            border-color: var(--uin-green) !important;
            transform: translateY(-1px);
        }}

        /* User Bubble */
        .gem-user-row {{
            display: flex;
            justify-content: flex-end;
            margin: 1.3rem 0 0.85rem 0;
        }}
        .gem-user-bubble {{
            background-color: var(--bg-bubble);
            color: var(--text-bubble);
            padding: 0.85rem 1.2rem;
            border-radius: 22px 22px 6px 22px;
            max-width: 78%;
            font-size: 0.94rem;
            font-weight: 500;
            line-height: 1.56;
            border: 1px solid var(--border-green);
        }}

        /* Assistant Header & Sparkle */
        .gem-ai-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-top: 0.35rem;
            margin-bottom: 0.5rem;
        }}
        .gem-sparkle-icon {{
            width: 28px;
            height: 28px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(135deg, #127ec6, #85c441);
            color: #ffffff;
            font-size: 0.92rem;
            flex-shrink: 0;
            box-shadow: 0 3px 10px rgba(18, 126, 198, 0.28);
        }}
        .gem-ai-name {{
            font-size: 0.92rem;
            font-weight: 700;
            color: var(--text-main);
        }}

        /* Pills & Citation Chips */
        .gem-pill-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin: 0.3rem 0 0.8rem 0;
        }}
        .gem-pill {{
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
            letter-spacing: 0.01em;
        }}
        .pill-green  {{ background: var(--uin-green-soft);  color: var(--uin-green-deep);  border: 1px solid var(--border-green); }}
        .pill-blue   {{ background: var(--uin-blue-soft);   color: var(--uin-blue-deep);   border: 1px solid var(--border-strong); }}
        .pill-bronze {{ background: var(--uin-bronze-soft); color: var(--uin-bronze);      border: 1px solid var(--border-subtle); }}
        .pill-amber  {{ background: var(--amber-bg);        color: var(--amber-txt);       border: 1px solid var(--amber-bd); }}
        .pill-red    {{ background: var(--red-bg);          color: var(--red-txt);         border: 1px solid var(--red-bd); }}

        .gem-citation-chip {{
            display: inline-flex;
            align-items: center;
            gap: 5px;
            background: var(--uin-blue-soft);
            border: 1px solid var(--border-strong);
            color: var(--uin-blue-deep);
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
        }}

        /* Quote Verbatim Card */
        .gem-quote-card {{
            background: var(--bg-quote);
            border: 1px solid var(--border-subtle);
            border-left: 3.5px solid var(--uin-blue);
            border-radius: 12px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.7rem;
            font-size: 0.875rem;
            line-height: 1.58;
            color: var(--text-main);
        }}

        /* Penafian Wasilah */
        .gem-disclaimer {{
            background: var(--bg-disclaimer);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 0.65rem 0.9rem;
            margin-top: 0.65rem;
            margin-bottom: 0.75rem;
            font-size: 0.78rem;
            color: var(--text-muted);
            line-height: 1.48;
        }}

        .gem-meta-strip {{
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            font-size: 0.76rem;
            color: var(--text-muted);
            margin-top: 0.55rem;
            margin-bottom: 0.25rem;
        }}

        /* FIX DARK MODE: Floating Bottom Container & Chat Input Pill */
        div[data-testid="stBottom"],
        div[data-testid="stBottom"] > div,
        div[data-testid="stBottomBlockContainer"],
        div[data-testid="stBottom"] [data-testid="stVerticalBlock"],
        div[data-testid="stBottom"] [data-testid="stVerticalBlockBorderWrapper"],
        .stChatFloatingInputContainer {{
            background: var(--bg-main) !important;
            background-color: var(--bg-main) !important;
        }}
        div[data-testid="stBottom"] {{
            border-top: 1px solid var(--border-subtle) !important;
            padding-top: 0.65rem !important;
            padding-bottom: 0.85rem !important;
        }}
        div[data-testid="stChatInput"] {{
            max-width: 820px !important;
            margin: 0 auto !important;
            background-color: transparent !important;
        }}
        div[data-testid="stChatInput"] > div {{
            background-color: var(--bg-input) !important;
            border: 1.5px solid var(--border-strong) !important;
            border-radius: 28px !important;
            padding: 4px 10px !important;
            box-shadow: var(--shadow-soft) !important;
        }}
        div[data-testid="stChatInput"] > div:focus-within {{
            border-color: var(--uin-blue) !important;
            box-shadow: 0 0 0 3px rgba(133, 196, 65, 0.22), var(--shadow-soft) !important;
        }}
        div[data-testid="stChatInput"] textarea {{
            background-color: transparent !important;
            color: var(--text-main) !important;
            -webkit-text-fill-color: var(--text-main) !important;
            caret-color: var(--uin-blue) !important;
            font-size: 0.94rem !important;
        }}
        div[data-testid="stChatInput"] textarea::placeholder {{
            color: var(--text-muted) !important;
            -webkit-text-fill-color: var(--text-muted) !important;
            opacity: 1 !important;
        }}
        button[data-testid="stChatInputSubmitButton"] {{
            background-color: var(--uin-blue-soft) !important;
            color: var(--uin-blue-deep) !important;
            border-radius: 999px !important;
        }}
        button[data-testid="stChatInputSubmitButton"] svg {{
            color: var(--uin-blue-deep) !important;
            fill: var(--uin-blue-deep) !important;
        }}

        /* FIX DARK MODE: Expander Header (details + summary) & Form Container */
        div[data-testid="stExpander"],
        div[data-testid="stExpander"] details,
        div[data-testid="stExpander"] summary,
        div[data-testid="stExpanderDetails"] {{
            background-color: var(--bg-surface) !important;
            color: var(--text-main) !important;
        }}
        div[data-testid="stExpander"] {{
            border: 1px solid var(--border-subtle) !important;
            border-radius: 14px !important;
            overflow: hidden !important;
            margin-bottom: 0.55rem !important;
        }}
        div[data-testid="stExpander"] summary {{
            padding: 0.78rem 1rem !important;
            border-radius: 14px !important;
        }}
        div[data-testid="stExpander"] summary:hover {{
            background-color: var(--bg-surface-hover) !important;
        }}
        div[data-testid="stExpander"] summary p,
        div[data-testid="stExpander"] summary span,
        div[data-testid="stExpander"] summary svg {{
            color: var(--text-main) !important;
            fill: var(--text-main) !important;
            font-weight: 600 !important;
            font-size: 0.91rem !important;
        }}
        div[data-testid="stForm"] {{
            background-color: var(--bg-surface) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: 14px !important;
        }}
        .gem-section-card {{
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 1.05rem 1.2rem;
            margin-bottom: 0.9rem;
            box-shadow: var(--shadow-card);
        }}
        .gem-ustadz-badge {{
            background: var(--uin-green-soft);
            border: 1px solid var(--border-green);
            color: var(--uin-green-deep);
            border-radius: 12px;
            padding: 0.55rem 0.75rem;
            font-size: 0.81rem;
            font-weight: 600;
            margin-bottom: 0.65rem;
        }}
        .gem-divider {{
            height: 1px;
            background: var(--border-subtle);
            margin: 1.15rem 0;
        }}
        .gem-recent-label {{
            font-size: 0.71rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: var(--uin-bronze);
            margin: 0.9rem 0 0.35rem 0.45rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_theme_css(st.session_state["dark_mode"])


@st.cache_resource
def get_local_service(_cache_version: str = "v2_persistent_multiuser") -> WasilahFiqhService:
    """Inisialisasi layanan lokal dengan versioned cache agar update modul backend langsung aktif di Streamlit Cloud."""
    import importlib
    import backend.hitl_db as hitl_mod
    import backend.rag_service as rag_mod

    if not hasattr(hitl_mod.HITLDatabase, "list_chat_sessions"):
        importlib.reload(hitl_mod)
        importlib.reload(rag_mod)
    return rag_mod.WasilahFiqhService(hitl_db=hitl_mod.HITLDatabase())


def check_api_alive(api_url: str) -> bool:
    try:
        r = requests.get(f"{api_url.rstrip('/')}/health", timeout=1.2)
        return r.status_code == 200
    except Exception:
        return False


def call_ustadz_login(use_api: bool, api_url: str, username: str, password: str) -> Optional[Dict[str, str]]:
    if use_api:
        resp = requests.post(
            f"{api_url.rstrip('/')}/api/v1/auth/ustadz/login",
            json={"username": username, "password": password},
            timeout=10,
        )
        if resp.status_code == 200:
            return resp.json()
        return None
    return ustadz_auth.authenticate(username, password)


def call_ustadz_logout(use_api: bool, api_url: str, token: Optional[str]) -> None:
    if not token:
        return
    if use_api:
        try:
            requests.post(
                f"{api_url.rstrip('/')}/api/v1/auth/ustadz/logout",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5,
            )
        except Exception:
            pass
    else:
        ustadz_auth.logout(token)


def call_ask(use_api: bool, api_url: str, question: str, user_name: str, use_cache: bool) -> Dict[str, Any]:
    if use_api:
        resp = requests.post(
            f"{api_url.rstrip('/')}/api/v1/ask",
            json={"question": question, "user_name": user_name, "use_verified_cache": use_cache},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    svc = get_local_service()
    res = svc.ask(AskRequest(question=question, user_name=user_name, use_verified_cache=use_cache))
    return res.model_dump()


def call_escalate(
    use_api: bool, api_url: str, query_id: int | None, question: str, draft: str, user_name: str, reason: str
) -> Dict[str, Any]:
    if use_api:
        resp = requests.post(
            f"{api_url.rstrip('/')}/api/v1/hitl/escalate",
            json={
                "query_id": query_id,
                "question": question,
                "ai_draft_answer": draft,
                "user_name": user_name,
                "reason": reason,
            },
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()
    svc = get_local_service()
    tid = svc.hitl_db.create_hitl_ticket(
        question=question,
        user_name=user_name,
        ai_draft_answer=draft,
        escalation_reason=reason,
        query_id=query_id,
    )
    return svc.hitl_db.get_hitl_ticket(tid) or {}


def call_list_hitl(use_api: bool, api_url: str, status: str = "ALL") -> List[Dict[str, Any]]:
    if use_api:
        resp = requests.get(f"{api_url.rstrip('/')}/api/v1/hitl/queue", params={"status": status}, timeout=15)
        resp.raise_for_status()
        return resp.json().get("tickets", [])
    return get_local_service().hitl_db.list_hitl_tickets(status=status)


def call_review_hitl(
    use_api: bool,
    api_url: str,
    token: str,
    ticket_id: int,
    action: str,
    verified_answer: str,
    reviewer_notes: str,
    add_to_cache: bool,
) -> Dict[str, Any]:
    if use_api:
        resp = requests.post(
            f"{api_url.rstrip('/')}/api/v1/hitl/{ticket_id}/review",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "action": action,
                "verified_answer": verified_answer,
                "reviewer_notes": reviewer_notes,
                "add_to_verified_cache": add_to_cache,
            },
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()
    session = ustadz_auth.validate_token(token)
    if not session:
        raise PermissionError("Sesi role Ustadz tidak valid. Silakan login ulang di menu ☰.")
    svc = get_local_service()
    updated = svc.hitl_db.review_hitl_ticket(
        ticket_id=ticket_id,
        reviewer_name=session["display_name"],
        action=action,
        verified_answer=verified_answer,
        reviewer_notes=reviewer_notes,
        add_to_verified_cache=add_to_cache,
    )
    if updated:
        svc.hitl_db.sync_ustadz_review_to_session(
            ticket_id=ticket_id,
            reviewer_name=session["display_name"],
            action=action,
            verified_answer=verified_answer,
            reviewer_notes=reviewer_notes,
        )
    return updated or {}


def call_list_sessions(use_api: bool, api_url: str, limit: int = 25) -> List[Dict[str, Any]]:
    if use_api:
        try:
            resp = requests.get(f"{api_url.rstrip('/')}/api/v1/sessions", params={"limit": limit}, timeout=10)
            resp.raise_for_status()
            return resp.json().get("sessions", [])
        except Exception:
            return []
    return get_local_service().hitl_db.list_chat_sessions(limit=limit)


def call_get_session(use_api: bool, api_url: str, session_id: str) -> Optional[Dict[str, Any]]:
    if use_api:
        try:
            resp = requests.get(f"{api_url.rstrip('/')}/api/v1/sessions/{session_id}", timeout=10)
            if resp.status_code == 200:
                return resp.json()
            return None
        except Exception:
            return None
    return get_local_service().hitl_db.get_session_detail(session_id)


def call_add_comment(
    use_api: bool,
    api_url: str,
    session_id: str,
    author_name: str,
    author_role: str,
    content: str,
    ustadz_token: Optional[str] = None,
) -> Dict[str, Any]:
    if use_api:
        headers = {"Authorization": f"Bearer {ustadz_token}"} if ustadz_token else {}
        resp = requests.post(
            f"{api_url.rstrip('/')}/api/v1/sessions/{session_id}/comments",
            headers=headers,
            json={"author_name": author_name, "content": content},
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()
    return get_local_service().hitl_db.add_thread_comment(
        session_id=session_id,
        author_name=author_name,
        author_role=author_role,
        content=content,
    )


if st.session_state["active_page"] == "hitl" and not st.session_state["ustadz_session"]:
    st.session_state["active_page"] = "chat"

api_url = st.session_state["api_url_val"]
use_api_mode = st.session_state["conn_mode_val"] == "api" and check_api_alive(api_url)
user_name = st.session_state["user_name_val"]
use_verified_cache = st.session_state["cache_toggle_val"]
ustadz_sess = st.session_state["ustadz_session"]


# ---------------- SIDEBAR: LOGO + NAMA + OPTION (☰) DI KANAN ----------------
with st.sidebar:
    col_logo, col_opt = st.columns([0.74, 0.26], vertical_alignment="center")
    with col_logo:
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:10px;padding:0.15rem 0.1rem;">
                {get_logo_svg(32)}
                <div>
                    <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.05rem;font-weight:700;color:var(--text-main);line-height:1.15;">WasilahFiqh</div>
                    <div style="font-size:0.71rem;color:var(--uin-bronze);font-weight:500;">Model Fatwa Hibrida</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_opt:
        with st.popover("☰", help="Pengaturan, Mode Gelap & Login Ustadz"):
            st.markdown("#### ⚙️ Opsi & Pengaturan")

            dark_toggled = st.toggle(
                "🌙 Mode Gelap",
                value=st.session_state["dark_mode"],
                key="opt_dark_mode_toggle",
            )
            if dark_toggled != st.session_state["dark_mode"]:
                st.session_state["dark_mode"] = dark_toggled
                st.rerun()

            new_name = st.text_input("Nama Pengguna", value=st.session_state["user_name_val"], key="opt_user_name")
            if new_name != st.session_state["user_name_val"]:
                st.session_state["user_name_val"] = new_name

            new_cache = st.checkbox(
                "Gunakan Jawaban Terverifikasi Ustadz",
                value=st.session_state["cache_toggle_val"],
                key="opt_cache_toggle",
            )
            if new_cache != st.session_state["cache_toggle_val"]:
                st.session_state["cache_toggle_val"] = new_cache

            st.divider()
            st.markdown("**🔐 Role Khusus Ustadz (HITL)**")
            cur_sess = st.session_state.get("ustadz_session")
            if cur_sess:
                st.markdown(
                    f'<div class="gem-ustadz-badge">✓ Aktif sebagai Ustadz<br/>'
                    f'{escape(cur_sess["display_name"])}<br/>'
                    f'<span style="font-weight:400;opacity:0.85;">@{escape(cur_sess["username"])}</span></div>',
                    unsafe_allow_html=True,
                )
                if st.button("🚪 Logout", key="opt_logout_ustadz", use_container_width=True):
                    call_ustadz_logout(use_api_mode, api_url, cur_sess.get("token"))
                    st.session_state["ustadz_session"] = None
                    st.session_state["active_page"] = "chat"
                    st.rerun()
            else:
                st.caption("Masuk sebagai Ustadz untuk mengakses Panel Verifikasi HITL.")
                with st.form("opt_ustadz_login_form", clear_on_submit=True):
                    u_user = st.text_input("Username Ustadz", placeholder="ustad")
                    u_pass = st.text_input("Kata Sandi", type="password", placeholder="••••••••")
                    login_btn = st.form_submit_button("Login sebagai Ustadz", type="primary", use_container_width=True)
                if login_btn:
                    session_data = call_ustadz_login(use_api_mode, api_url, u_user, u_pass)
                    if session_data:
                        st.session_state["ustadz_session"] = session_data
                        st.session_state["active_page"] = "hitl"
                        st.rerun()
                    else:
                        st.error("Username atau kata sandi Ustadz salah.")
                st.caption("Akun: `ustad` / `password`")

            st.divider()
            st.markdown("**🔌 Koneksi Backend**")
            new_url = st.text_input("URL REST API", value=st.session_state["api_url_val"], key="opt_api_url")
            if new_url != st.session_state["api_url_val"]:
                st.session_state["api_url_val"] = new_url

            conn_idx = 1 if st.session_state["conn_mode_val"] == "api" else 0
            conn_choice = st.radio(
                "Mode Backend",
                ["Terintegrasi (Lokal)", "REST API Server"],
                index=conn_idx,
                key="opt_conn_radio",
            )
            st.session_state["conn_mode_val"] = "api" if conn_choice == "REST API Server" else "local"
            if conn_choice == "REST API Server" and not check_api_alive(st.session_state["api_url_val"]):
                st.caption("⚠️ Server API belum aktif; otomatis menggunakan mode lokal.")

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    if st.button("＋   Percakapan Baru", type="primary", use_container_width=True):
        st.session_state["active_session_id"] = None
        st.session_state["active_page"] = "chat"
        st.rerun()

    if ustadz_sess:
        st.markdown('<div class="gem-recent-label">Role Ustadz</div>', unsafe_allow_html=True)
        pending_count = len(call_list_hitl(use_api_mode, api_url, status="PENDING"))
        hitl_label = f"🛡️   Panel Ustadz (HITL){f'  ·  {pending_count}' if pending_count else ''}"
        if st.button(
            hitl_label,
            key="nav_hitl",
            type="primary" if st.session_state["active_page"] == "hitl" else "secondary",
            use_container_width=True,
        ):
            st.session_state["active_page"] = "hitl"
            st.rerun()

    # Terbaru: Histori persisten SQLite lintas pengguna & Ustadz (1 percakapan = 1 item)
    persistent_sessions = call_list_sessions(use_api_mode, api_url, limit=25)
    if persistent_sessions:
        st.markdown('<div class="gem-recent-label">Riwayat & Diskusi</div>', unsafe_allow_html=True)
        for s_item in persistent_sessions:
            sid = s_item["session_id"]
            title_raw = s_item["title"]
            creator = s_item.get("creator_name", "Pengguna")
            c_cnt = int(s_item.get("comment_count", 0))
            short_title = title_raw[:22] + ("..." if len(title_raw) > 22 else "")
            comment_tag = f" · 💬{c_cnt}" if c_cnt > 0 else ""
            is_active = (
                st.session_state["active_page"] == "chat"
                and st.session_state.get("active_session_id") == sid
            )
            if st.button(
                f"💬  {short_title} ({creator[:10]}{comment_tag})",
                key=f"recent_sess_{sid}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["active_session_id"] = sid
                st.session_state["active_page"] = "chat"
                st.rerun()


# ---------------- HELPER RENDERING ----------------
def render_top_header(subtitle: str) -> None:
    if st.session_state.get("ustadz_session"):
        badge_txt = f"🛡️ {st.session_state['ustadz_session']['display_name'].split(',')[0]}"
        badge_cls = "uin-role-pill uin-role-pill-ustadz"
    else:
        badge_txt = "✦ 100 Fatwa MUI · Hybrid RAG"
        badge_cls = "uin-role-pill"

    st.markdown(
        f"""
        <div class="uin-topbar">
            <div class="uin-brand-wrap">
                <span class="uin-brand-name">WasilahFiqh</span>
                <span style="color:var(--border-strong);">/</span>
                <span class="uin-brand-sub">{escape(subtitle)}</span>
            </div>
            <span class="{badge_cls}">{escape(badge_txt)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_guardrail_pills(guardrail: Dict[str, Any], verified_by: str | None) -> None:
    status = guardrail["status"]
    score = guardrail["top_similarity_score"]
    status_map = {
        "ANSWERED_GROUNDED": ("pill-green", "✓ Terverifikasi Korpus"),
        "VERIFIED_CACHE_HIT": ("pill-blue", "✦ Terverifikasi Ustadz"),
        "SYSTEM_TRANSPARENCY_CORPUS": ("pill-blue", "📚 Data Korpus Backend"),
        "SYSTEM_TRANSPARENCY_AUDIT": ("pill-green", "📊 Audit Etika Backend"),
        "ANSWERED_LOW_CONFIDENCE": ("pill-amber", "⚠ Confidence Menengah"),
        "ABSTAINED_NO_REFERENCE": ("pill-red", "⛔ Abstention · Di Luar Korpus"),
        "ESCALATED_SENSITIVE": ("pill-red", "🛡️ Eskalasi Wajib Ustadz"),
    }
    cls, nice_label = status_map.get(status, ("pill-bronze", status))

    pills = [f'<span class="gem-pill {cls}">{nice_label}</span>']
    if status not in ("SYSTEM_TRANSPARENCY_CORPUS", "SYSTEM_TRANSPARENCY_AUDIT"):
        pills.append(f'<span class="gem-pill pill-bronze">Relevansi {score:.2f}</span>')
    if verified_by:
        pills.append(f'<span class="gem-pill pill-blue">Oleh {escape(verified_by)}</span>')
    for tag in guardrail.get("maqashid_tags", [])[:3]:
        pills.append(f'<span class="gem-pill pill-green">{escape(tag)}</span>')

    st.markdown(f'<div class="gem-pill-row">{"".join(pills)}</div>', unsafe_allow_html=True)


# ============================================================
# PAGE 1: PERCAKAPAN (HISTORI PERSISTEN + INTERAKSI USTADZ & PENGGUNA LAIN)
# ============================================================
if st.session_state["active_page"] == "chat":
    render_top_header("Asisten Fikih Terbimbing")
    active_sid = st.session_state.get("active_session_id")
    session_detail = call_get_session(use_api_mode, api_url, active_sid) if active_sid else None
    active_messages = session_detail["messages"] if session_detail else []
    active_comments = session_detail["comments"] if session_detail else []

    if not active_messages:
        display_who = (
            st.session_state["ustadz_session"]["display_name"].split(",")[0]
            if st.session_state.get("ustadz_session")
            else (user_name.split()[0] if user_name.strip() else "Sahabat")
        )
        st.markdown(
            f"""
            <div class="gem-hero">
                <div class="gem-hero-greeting">Assalamu'alaikum, {escape(display_who)}</div>
                <p class="gem-hero-sub">Apa persoalan fikih yang ingin Anda telusuri hari ini?</p>
            </div>
            <div class="gem-suggest-label">Saran Penelusuran Fatwa & Transparansi Sistem</div>
            """,
            unsafe_allow_html=True,
        )

        suggestions = [
            (
                "💻  Software Bajakan & HKI\nFatwa MUI No. 1/MUNAS VII/2005",
                "Apa hukum menggunakan software bajakan atau crack aplikasi tanpa izin menurut Fatwa MUI tentang HKI?",
            ),
            (
                "💳  Pinjol Berbunga & Sebar Data\nKeputusan Ijtima Ulama MUI VII",
                "Bagaimana hukum pinjaman online (pinjol) yang mengenakan bunga dan menyebarkan data pribadi?",
            ),
            (
                "🛒  Dropship & Wakaf Uang\nFatwa DSN-MUI 145/2021 & Wakaf",
                "Apakah jual beli dengan sistem dropship di marketplace dibolehkan menurut Fatwa DSN-MUI?",
            ),
            (
                "🛡️  Uji Guardrail Sensitif (HITL)\nEskalasi otomatis kasus talak via chat",
                "Suami saya mengucapkan kata talak tiga saat marah lewat chat WhatsApp, apakah jatuh talak?",
            ),
        ]

        cols = st.columns(4)
        for i, (label, prompt_text) in enumerate(suggestions):
            if cols[i].button(label, key=f"sug_{i}", use_container_width=True):
                st.session_state["pending_prompt"] = prompt_text
                st.rerun()

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        c_t1, c_t2, c_t3 = st.columns(3)
        if c_t1.button("📚  Daftar Korpus Fatwa (100 Fatwa)\nTanyakan seluruh fatwa MUI yang tersedia", key="sug_corpus", use_container_width=True):
            st.session_state["pending_prompt"] = "Daftar korpus fatwa MUI apa saja yang tersedia di sistem ini?"
            st.rerun()
        if c_t2.button("📊  Tampilkan Audit Etika\nTanyakan statistik kepatuhan & guardrail backend", key="sug_audit", use_container_width=True):
            st.session_state["pending_prompt"] = "Tampilkan laporan audit etika dan statistik guardrail sistem saat ini"
            st.rerun()
        if c_t3.button("🧪  Uji Anti-Halusinasi\nCoba pertanyaan resep rendang di luar korpus", key="sug_ood", use_container_width=True):
            st.session_state["pending_prompt"] = "Bagaimana resep cara memasak rendang daging sapi khas Padang yang empuk?"
            st.rerun()

    for idx, item in enumerate(active_messages):
        asker_label = item.get("asked_by", user_name)
        st.markdown(
            f'<div class="gem-user-row"><div class="gem-user-bubble">'
            f'<div style="font-size:0.72rem;opacity:0.78;margin-bottom:3px;">👤 {escape(str(asker_label))}</div>'
            f'{escape(item["question"])}</div></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="gem-ai-header">
                {get_logo_svg(26)}
                <span class="gem-ai-name">WasilahFiqh</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        render_guardrail_pills(item["guardrail"], item.get("verified_by"))
        st.markdown(item["answer"])

        citations = item.get("citations", [])
        if citations:
            chips_html = "".join(
                f'<span class="gem-citation-chip">📄 {escape(c["fatwa_id"])} · hlm. {c["halaman"]}</span>'
                for c in citations
            )
            st.markdown(f'<div class="gem-pill-row" style="margin-top:0.55rem;">{chips_html}</div>', unsafe_allow_html=True)

            with st.expander(f"🔎 Tabayyun — Lihat {len(citations)} Sumber Sitasi & Kutipan Asli Fatwa"):
                for c in citations:
                    st.markdown(
                        f"""
                        <div class="gem-quote-card">
                            <div style="font-weight:700;color:var(--uin-blue-deep);margin-bottom:4px;">
                                [{escape(c['fatwa_id'])}, hlm. {c['halaman']}] — {escape(c['nomor_fatwa'])}: {escape(c['judul'])}
                            </div>
                            <div style="font-size:0.77rem;color:var(--uin-bronze);margin-bottom:8px;">
                                {escape(c['lembaga'])} · {escape(c['bagian'])} ·
                                Skor Hybrid <b>{c['hybrid_score']:.3f}</b> (FAISS {c['vector_score']:.3f} / BM25 {c['lexical_score']:.3f})
                            </div>
                            <div>“{escape(c['kutipan_asli'])}”</div>
                            <div style="font-size:0.78rem;color:var(--uin-green-deep);margin-top:8px;">
                                Dalil Utama: {escape(c['dalil_utama'])}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        ticket_txt = f" · Tiket HITL #{item['hitl_ticket_id']}" if item.get("hitl_ticket_id") else ""
        st.markdown(
            f"""
            <div class="gem-meta-strip">
                <span>📌 {escape(item['guardrail'].get('dalil_etika', '-'))}{ticket_txt}</span>
            </div>
            <div class="gem-disclaimer">{escape(item['disclaimer'])}</div>
            """,
            unsafe_allow_html=True,
        )

        # Tampilkan Balasan Resmi Ustadz langsung di dalam chat jika tiket HITL sudah diverifikasi
        hitl_rev = item.get("hitl_review")
        if hitl_rev and hitl_rev.get("status") in ("APPROVED", "CORRECTED", "REJECTED") and hitl_rev.get("verified_answer"):
            notes_html = (
                f"<div style='font-size:0.8rem;margin-top:6px;opacity:0.9;'>Catatan Dalil: {escape(str(hitl_rev['reviewer_notes']))}</div>"
                if hitl_rev.get("reviewer_notes")
                else ""
            )
            st.markdown(
                f"""
                <div class="gem-ustadz-badge" style="margin-top:0.65rem;padding:0.8rem 1rem;">
                    <div style="font-weight:700;margin-bottom:5px;">
                        🛡️ Balasan Resmi Ustadz ({escape(str(hitl_rev.get('reviewer_name', 'Admin')))}) · {escape(str(hitl_rev['status']))}
                    </div>
                    <div style="font-weight:400;line-height:1.58;">{escape(str(hitl_rev['verified_answer']))}</div>
                    {notes_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

        is_meta = item["guardrail"]["status"] in ("SYSTEM_TRANSPARENCY_CORPUS", "SYSTEM_TRANSPARENCY_AUDIT")
        if not item.get("hitl_ticket_id") and not is_meta:
            if st.button("📨 Ajukan Verifikasi ke Ustadz (HITL)", key=f"esc_{active_sid}_{idx}_{item['query_id']}"):
                ticket = call_escalate(
                    use_api_mode,
                    api_url,
                    query_id=item["query_id"],
                    question=item["question"],
                    draft=item["answer"],
                    user_name=user_name,
                    reason="Permintaan verifikasi manual oleh pengguna (Prinsip Tabayyun)",
                )
                tid = ticket.get("ticket_id")
                if tid and active_sid:
                    get_local_service().hitl_db.attach_ticket_to_message(active_sid, item["query_id"], int(tid))
                st.success(f"Pertanyaan diteruskan ke Panel Ustadz (Tiket #{tid}).")
                st.rerun()

        st.markdown('<div class="gem-divider"></div>', unsafe_allow_html=True)

    # Panel Interaksi & Diskusi Antar Pengguna dan Ustadz pada Percakapan Aktif
    if active_sid and session_detail:
        with st.expander(f"💬 Diskusi & Interaksi Ustadz / Pengguna Lain ({len(active_comments)})", expanded=(len(active_comments) > 0)):
            if not active_comments:
                st.caption("Belum ada tanggapan. Ustadz maupun pengguna lain dapat berdiskusi atau menanggapi topik ini di bawah.")
            else:
                for cm in active_comments:
                    is_ust = cm.get("author_role") == "ustadz"
                    badge_cls = "pill-green" if is_ust else "pill-blue"
                    role_lbl = f"🛡️ {cm['author_name']} (Ustadz)" if is_ust else f"👤 {cm['author_name']}"
                    st.markdown(
                        f"""
                        <div class="gem-quote-card" style="border-left-color:{'var(--uin-green)' if is_ust else 'var(--uin-blue)'};">
                            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px;">
                                <span class="gem-pill {badge_cls}">{escape(role_lbl)}</span>
                                <span style="font-size:0.73rem;color:var(--text-muted);">{escape(str(cm.get('created_at', '')))}</span>
                            </div>
                            <div style="white-space:pre-wrap;">{escape(cm['content'])}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            with st.form(f"comment_form_{active_sid}", clear_on_submit=True):
                if ustadz_sess:
                    reply_author = ustadz_sess["display_name"]
                    reply_role = "ustadz"
                    st.caption(f"Membalas sebagai **🛡️ {reply_author} (Ustadz)**")
                else:
                    reply_author = user_name
                    reply_role = "pengguna"
                    st.caption(f"Berdiskusi sebagai **👤 {reply_author}** (ubah nama di menu ☰)")
                comment_text = st.text_area(
                    "Tulis tanggapan atau balasan:",
                    value="",
                    placeholder="Tulis tanggapan, penjelasan tambahan, atau pertanyaan lanjutan untuk Ustadz & pengguna lain...",
                    height=80,
                )
                if st.form_submit_button("💬 Kirim Tanggapan", type="primary"):
                    if len(comment_text.strip()) < 2:
                        st.warning("Tanggapan terlalu singkat.")
                    else:
                        call_add_comment(
                            use_api_mode,
                            api_url,
                            session_id=active_sid,
                            author_name=reply_author,
                            author_role=reply_role,
                            content=comment_text.strip(),
                            ustadz_token=ustadz_sess.get("token") if ustadz_sess else None,
                        )
                        st.rerun()

    typed_prompt = st.chat_input("Tanyakan fikih ekonomi digital, HKI software, daftar korpus fatwa, atau audit etika...")
    active_prompt = st.session_state.pop("pending_prompt", None) or typed_prompt

    if active_prompt and active_prompt.strip():
        with st.spinner("✦ Menelusuri 100 korpus fatwa & menjalankan Guardrail Syariah..."):
            try:
                asker = ustadz_sess["display_name"] if ustadz_sess else user_name
                result = call_ask(use_api_mode, api_url, active_prompt.strip(), asker, use_verified_cache)
                new_sid = get_local_service().hitl_db.save_chat_turn(
                    session_id=st.session_state.get("active_session_id"),
                    user_name=asker,
                    question=active_prompt.strip(),
                    response_dict=result,
                )
                st.session_state["active_session_id"] = new_sid
                st.rerun()
            except Exception as exc:
                st.error(f"Terjadi kesalahan saat memproses pertanyaan: {exc}")


# ============================================================
# PAGE 2: PANEL USTADZ (KHUSUS ROLE USTADZ — RINGKAS: HANYA PERTANYAAN -> KLIK BUKA KUESIONER KOSONG)
# ============================================================
elif st.session_state["active_page"] == "hitl" and st.session_state.get("ustadz_session"):
    ustadz_info = st.session_state["ustadz_session"]
    render_top_header("Panel Verifikator Ustadz (HITL)")

    filter_status = st.selectbox("Filter Status", ["PENDING", "ALL", "APPROVED", "CORRECTED", "REJECTED"])
    tickets = call_list_hitl(use_api_mode, api_url, status=filter_status)

    if not tickets:
        st.info("Belum ada pertanyaan pada filter status ini.")
    else:
        for t in tickets:
            status_tag = f" [{t['status']}]" if filter_status == "ALL" else ""
            with st.expander(f"❓ {t['question']}{status_tag}", expanded=False):
                if t["status"] == "PENDING":
                    with st.form(f"rev_form_{t['ticket_id']}"):
                        action = st.selectbox("Keputusan Verifikasi", ["APPROVED", "CORRECTED", "REJECTED"])
                        verified_ans = st.text_area(
                            "Jawaban Final Terverifikasi:",
                            value="",
                            placeholder="Tulis jawaban terverifikasi beserta rujukan fatwa / dalil di sini...",
                            height=130,
                        )
                        notes = st.text_input(
                            "Catatan Dalil / Rujukan Tambahan:",
                            value="",
                            placeholder="Contoh: Merujuk Fatwa MUI dan kaidah fikih terkait.",
                        )
                        save_cache = st.checkbox("Simpan ke Verified Cache", value=True)
                        if st.form_submit_button("✅ Simpan Keputusan Verifikasi", type="primary"):
                            if len(verified_ans.strip()) < 5:
                                st.warning("Mohon isi jawaban final terverifikasi (minimal 5 karakter).")
                            else:
                                call_review_hitl(
                                    use_api_mode,
                                    api_url,
                                    ustadz_info["token"],
                                    t["ticket_id"],
                                    action,
                                    verified_ans.strip(),
                                    notes.strip(),
                                    save_cache,
                                )
                                st.success(
                                    f"Pertanyaan berhasil diverifikasi ({action}) oleh {ustadz_info['display_name']}."
                                )
                                st.rerun()
                else:
                    st.markdown(
                        f'<div class="gem-ustadz-badge">'
                        f'Status: <b>{escape(t["status"])}</b> · Diverifikasi oleh '
                        f'<b>{escape(str(t.get("reviewer_name") or "-"))}</b> pada '
                        f'<code>{escape(str(t.get("reviewed_at") or "-"))}</code></div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(t.get("verified_answer", ""))
                    if t.get("reviewer_notes"):
                        st.caption(f"Catatan: {t.get('reviewer_notes')}")
