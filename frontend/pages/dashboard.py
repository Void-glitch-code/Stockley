"""
pages/dashboard.py — lightweight home page: centered welcome hero, the
top-5 global stocks quick-access grid, and market movers. Everything else
(ticker selection, main chart, TradingView, peer comparison, stat cards)
now lives on the Forecast page, which serves as the full stock deep-dive.
"""
import requests
import streamlit as st

from theme import vspace, card_marker, format_price, SPACE_SM, SPACE_MD, SPACE_LG, BORDER, GREEN, RED, SUBTEXT
from data import fetch_stocks, fetch_trending, fetch_quick_stats

# ----------------------------------------------------------------------------
# HEADER — centered
# ----------------------------------------------------------------------------
st.markdown(
    """
    <div style="display:flex; flex-direction:column; align-items:center;
                text-align:center; max-width:640px; margin:0 auto;">
        <span class="stockley-icon" style="font-size:36px; margin-bottom:6px;">📈</span>
        <div class="stockley-title">Stockley</div>
        <div class="stockley-caption">Real historical data, served from your FastAPI backend.</div>
    </div>
    """,
    unsafe_allow_html=True,
)
vspace(SPACE_LG)

# ----------------------------------------------------------------------------
# Welcome / hero card
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    st.markdown(
        f"""
        <div style="text-align:center; max-width:760px; margin:0 auto;">
            <div class="stat-value" style="font-size:22px; margin-bottom:8px;">Welcome to Stockley 👋</div>
            <div style="color:{SUBTEXT}; font-size:15px; line-height:1.6;">
                A stock market platform built for people who are new to investing —
                not a trading signal generator. Explore real historical data across
                30 India and global stocks, see honestly-evaluated forecasts, and
                learn the fundamentals along the way.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    vspace(SPACE_MD)

    link_cols = st.columns(4, gap="medium")
    with link_cols[0]:
        st.page_link("pages/forecast.py", label="🔮  Forecast", use_container_width=True,
                     help="Full stock detail: chart, forecast, TradingView, peer comparison")
    with link_cols[1]:
        st.page_link("pages/performance.py", label="📈  Performance", use_container_width=True,
                     help="Trailing returns, volatility, 52-week range")
    with link_cols[2]:
        st.page_link("pages/watchlist.py", label="⭐  Watchlist", use_container_width=True,
                     help="Track the stocks you care about")
    with link_cols[3]:
        st.page_link("pages/education.py", label="🎓  Learn", use_container_width=True,
                     help="Glossary, investing basics, what the ML results mean")

vspace(SPACE_MD)

try:
    stocks = fetch_stocks()
except requests.exceptions.ConnectionError:
    st.error(
        "Can't reach the backend at http://localhost:8000. "
        "Make sure `uvicorn app.main:app --reload` is running."
    )
    st.stop()
except requests.exceptions.HTTPError as e:
    st.error(f"Backend returned an error: {e}")
    st.stop()

if not stocks:
    st.warning("No stocks found in the database yet. Run the data fetcher first.")
    st.stop()

symbol_list = [s["symbol"] for s in stocks]

QUICK_ACCESS = [
    ("AAPL", "Apple"), ("NVDA", "NVIDIA"), ("MSFT", "Microsoft"),
    ("GOOGL", "Alphabet"), ("AMD", "AMD"),
]

# ----------------------------------------------------------------------------
# Top 5 global stocks — quick access
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    st.markdown('<div class="stockley-card-label">Top Global Stocks</div>', unsafe_allow_html=True)
    quick_cols = st.columns(5, gap="medium")
    for col, (sym, display_name) in zip(quick_cols, QUICK_ACCESS):
        with col:
            if sym not in symbol_list:
                st.markdown(
                    f'<div class="quick-ticker">{sym}</div>'
                    f'<div class="stat-value" style="font-size:14px;">Not tracked yet</div>',
                    unsafe_allow_html=True,
                )
                continue
            stats = fetch_quick_stats(sym)
            price_str = format_price(sym, stats["last_price"] if stats else None)
            pct = stats.get("pct_change") if stats else None
            badge = ""
            if pct is not None:
                cls = "badge-green" if pct > 0 else ("badge-red" if pct < 0 else "badge-flat")
                arrow = "↑" if pct > 0 else ("↓" if pct < 0 else "•")
                badge = f'<span class="stat-badge {cls}">{arrow} {abs(pct):.2f}%</span>'
            st.markdown(
                f"""
                <div class="stat-label">{display_name}</div>
                <div class="quick-ticker">{sym}</div>
                <div class="stat-value" style="font-size:20px;">{price_str}</div>
                {badge}
                """,
                unsafe_allow_html=True,
            )
            vspace(SPACE_SM)
            if st.button("View chart", key=f"quick_{sym}", use_container_width=True):
                st.session_state["ticker_pills"] = sym
                st.session_state["selected_symbol"] = sym
                st.switch_page("pages/forecast.py")

vspace(SPACE_MD)

# ----------------------------------------------------------------------------
# Market Movers
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    st.markdown('<div class="stockley-card-label">Market Movers — Today\'s Top Gainers & Losers</div>', unsafe_allow_html=True)
    trending = fetch_trending()
    if not trending:
        st.caption("Trending data unavailable — check the backend is running and /api/market/trending is up.")
    else:
        gainers = trending.get("gainers", [])
        losers = trending.get("losers", [])
        mv_left, mv_right = st.columns(2, gap="large")
        with mv_left:
            st.markdown(f'<div class="stat-label" style="color:{GREEN};">Top Gainers</div>', unsafe_allow_html=True)
            if not gainers:
                st.caption("No gainers to show.")
            for item in gainers[:5]:
                sym = item["symbol"]
                price_str = format_price(sym, item.get("price"))
                pct = item.get("pct_change", 0.0)
                st.markdown(
                    f"""
                    <div style="display:flex; justify-content:space-between; align-items:center;
                                padding:10px 0; border-bottom:1px solid {BORDER};">
                        <div>
                            <div class="quick-ticker">{sym}</div>
                            <div class="stockley-caption">{item.get("name", "")}</div>
                        </div>
                        <div style="text-align:right;">
                            <div class="stat-value" style="font-size:16px; margin-bottom:2px;">{price_str}</div>
                            <span class="stat-badge badge-green">↑ {abs(pct):.2f}%</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        with mv_right:
            st.markdown(f'<div class="stat-label" style="color:{RED};">Top Losers</div>', unsafe_allow_html=True)
            if not losers:
                st.caption("No losers to show.")
            for item in losers[:5]:
                sym = item["symbol"]
                price_str = format_price(sym, item.get("price"))
                pct = item.get("pct_change", 0.0)
                st.markdown(
                    f"""
                    <div style="display:flex; justify-content:space-between; align-items:center;
                                padding:10px 0; border-bottom:1px solid {BORDER};">
                        <div>
                            <div class="quick-ticker">{sym}</div>
                            <div class="stockley-caption">{item.get("name", "")}</div>
                        </div>
                        <div style="text-align:right;">
                            <div class="stat-value" style="font-size:16px; margin-bottom:2px;">{price_str}</div>
                            <span class="stat-badge badge-red">↓ {abs(pct):.2f}%</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )