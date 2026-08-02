"""
Single source of truth for Stockley's visual theme -- color tokens, the
global CSS block, and small UI helpers (card_marker, stat_card, vspace,
format_price). Import this in every page so the look stays consistent
without copy-pasting the same constants everywhere.

Usage (top of every page/app.py):
    from theme import inject_css, vspace, card_marker, stat_card, format_price, COLORS
    inject_css()
"""
import streamlit as st

# ----------------------------------------------------------------------------
# THEME TOKENS — dark + cyan/violet accent
# ----------------------------------------------------------------------------
BG          = "#050505"
PANEL       = "rgba(20,20,20,0.85)"
PANEL_SOFT  = "rgba(12,12,12,0.75)"
BORDER      = "rgba(255,255,255,0.08)"

TEXT        = "#FFFFFF"
SUBTEXT     = "#9CA3AF"

ACCENT      = "#00E5FF"
ACCENT_SOFT = "rgba(0,229,255,0.15)"
ACCENT_2    = "#8B5CF6"

GREEN       = "#00FF99"
GREEN_BG    = "rgba(0,255,153,0.12)"

RED         = "#FF4D6D"
RED_BG      = "rgba(255,77,109,0.12)"

GRID_LINE   = "rgba(255,255,255,0.04)"

SPACE_SM = 8
SPACE_MD = 16
SPACE_LG = 24


def vspace(px: int = SPACE_MD):
    st.markdown(f'<div style="height:{px}px"></div>', unsafe_allow_html=True)


def card_marker():
    st.markdown('<div class="stockley-card-marker"></div>', unsafe_allow_html=True)


def format_price(symbol: str, value) -> str:
    """India-listed symbols (.NS / .BSE) are quoted in ₹; everything else is USD."""
    if value is None:
        return "N/A"
    currency = "₹" if symbol.endswith((".NS", ".BSE")) else "$"
    return f"{currency}{value:,.2f}"


def stat_card(label: str, value: str, pct=None):
    """Renders one grid cell: a bordered card with a label, big value, and optional badge."""
    badge = ""
    if pct is not None:
        cls = "badge-green" if pct > 0 else ("badge-red" if pct < 0 else "badge-flat")
        arrow = "↑" if pct > 0 else ("↓" if pct < 0 else "•")
        badge = f'<span class="stat-badge {cls}">{arrow} {abs(pct):.2f}%</span>'
    with st.container(border=True):
        card_marker()
        st.markdown(
            f"""
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}</div>
            {badge}
            """,
            unsafe_allow_html=True,
        )


def inject_css():
    """Call once per page (Streamlit re-runs the whole script per page nav,
    so each page needs its own inject_css() call at the top)."""
    st.markdown(
        f"""
        <style>
          @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&display=swap');

          .stApp {{
                background:
                    radial-gradient(circle at top left, rgba(0,229,255,0.08), transparent 35%),
                    radial-gradient(circle at bottom right, rgba(139,92,246,0.08), transparent 35%),
                    {BG};
            }}

            #MainMenu {{visibility:hidden;}}
            footer {{visibility:hidden;}}
            header {{visibility:hidden;}}

            .stockley-header {{ display:flex; align-items:center; gap:14px; margin-bottom: 4px; }}
            .stockley-icon {{ font-size: 30px; }}
            .stockley-title {{
                font-size: 32px;
                font-weight: 800;
                letter-spacing: 0.5px;
                line-height: 1.2;
                background: linear-gradient(90deg, {ACCENT}, {ACCENT_2}, {ACCENT});
                background-size: 200% auto;
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                animation: shine 4s linear infinite;
            }}
            @keyframes shine {{ to {{ background-position: 200% center; }} }}
            .stockley-caption {{ font-size: 14px; color: {SUBTEXT}; margin-top: 2px; }}

            div[data-testid="stVerticalBlock"]:has(> div.stockley-card-marker) {{
                background: linear-gradient(135deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
                backdrop-filter: blur(28px);
                -webkit-backdrop-filter: blur(28px);
                border: 1px solid rgba(255,255,255,0.10);
                border-radius: 20px;
                padding: 22px 22px 24px 22px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.05);
                transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
            }}
            div[data-testid="stVerticalBlock"]:has(> div.stockley-card-marker):hover {{
                transform: translateY(-4px);
                border-color: rgba(0,229,255,0.35);
                box-shadow: 0 12px 40px rgba(0,0,0,0.60), 0 0 25px rgba(0,229,255,0.15), 0 0 60px rgba(139,92,246,0.08);
            }}
            .stockley-card-marker {{ display:none; }}
            .stockley-card-label {{
                font-size: 12px; font-weight: 600; letter-spacing: 1.2px;
                text-transform: uppercase; color: {SUBTEXT}; margin-bottom: 12px;
            }}

            div[data-testid="stButtonGroup"] button {{
                border-radius: 999px !important; border: 1px solid {BORDER} !important;
                background: {PANEL_SOFT} !important; color: {TEXT} !important;
            }}
            div[data-testid="stButtonGroup"] button[kind="primary"],
            div[data-testid="stButtonGroup"] button[aria-checked="true"] {{
                background: {ACCENT_SOFT} !important; border-color: {ACCENT} !important; color: {ACCENT} !important;
            }}

            .stat-label {{
                font-size: 11px; font-weight: 600; letter-spacing: 1.4px;
                text-transform: uppercase; color: {SUBTEXT}; margin-bottom: 8px;
            }}
            .stat-value {{
                font-family: 'JetBrains Mono', ui-monospace, monospace;
                font-variant-numeric: tabular-nums; font-size: 30px; font-weight: 700;
                color: {TEXT}; margin-bottom: 10px; line-height: 1.15;
            }}
            .quick-ticker {{
                font-family: 'JetBrains Mono', ui-monospace, monospace;
                font-size: 15px; font-weight: 700; letter-spacing: 0.5px;
                color: {ACCENT}; margin-bottom: 4px;
            }}
            div[data-testid="column"] button {{
                border-radius: 12px !important; border: 1px solid {BORDER} !important;
                background: {PANEL_SOFT} !important; color: {SUBTEXT} !important; font-size: 12px !important;
            }}
            div[data-testid="column"] button:hover {{ border-color: {ACCENT} !important; color: {ACCENT} !important; }}

            .stat-badge {{
                display: inline-block; font-family: 'JetBrains Mono', ui-monospace, monospace;
                font-variant-numeric: tabular-nums; font-size: 12px; font-weight: 600;
                padding: 3px 10px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.08);
                backdrop-filter: blur(12px);
            }}
            .badge-green {{ background: {GREEN_BG}; color: {GREEN}; }}
            .badge-red   {{ background: {RED_BG};   color: {RED}; }}
            .badge-flat  {{ background: {ACCENT_SOFT}; color: {ACCENT}; }}
            .badge-predicted {{ background: {ACCENT_SOFT}; color: {ACCENT}; font-style: normal; }}

            div[data-testid="stExpander"] {{
                background: rgba(255,255,255,0.03) !important; backdrop-filter: blur(24px);
                border-radius: 18px !important; border: 1px solid rgba(255,255,255,0.08) !important;
            }}
            div[data-testid="stDataFrame"] {{ border-radius: 10px; overflow: hidden; }}
            div[data-testid="stCaptionContainer"] p {{ color: {SUBTEXT}; }}
            hr {{ border-color: {BORDER}; }}

            ::-webkit-scrollbar {{ width: 8px; }}
            ::-webkit-scrollbar-thumb {{ background: rgba(0,229,255,0.5); border-radius: 20px; }}

            /* -- Auth widget (sidebar) ------------------------------------ */
            .auth-status {{
                font-family: 'JetBrains Mono', ui-monospace, monospace;
                font-size: 13px; color: {ACCENT}; padding: 8px 0;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )