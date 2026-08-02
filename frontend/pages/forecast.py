"""
pages/dashboard.py — main overview page: quick-access grid, ticker/horizon
controls, stat cards, candlestick chart + TradingView, peer comparison,
market movers, raw data.

CSS and auth are already handled by app.py before this page runs.
"""
import requests
import streamlit as st
import pandas as pd
from streamlit_lightweight_charts import renderLightweightCharts

from theme import (
    vspace, card_marker, stat_card, format_price,
    SPACE_SM, SPACE_MD, SPACE_LG, PANEL, SUBTEXT, BORDER, GREEN, RED, ACCENT, GRID_LINE,
)
from data import fetch_stocks, fetch_stock_detail, fetch_prediction, fetch_trending, fetch_quick_stats
from streamlit_tradingview import render_tradingview_link, render_tradingview_widget

st.markdown(
    """
    <div class="stockley-header">
        <span class="stockley-icon">📈</span>
        <div>
            <div class="stockley-title">Stockley</div>
            <div class="stockley-caption">Real historical data, served from your FastAPI backend.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
vspace(SPACE_LG)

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
name_by_symbol = {s["symbol"]: s["name"] for s in stocks}

TIME_HORIZONS = {
    "1 Month": 21, "3 Months": 63, "6 Months": 126,
    "1 Year": 252, "5 Years": 1260, "10 Years": 2520,
}
QUICK_ACCESS = [
    ("AAPL", "Apple"), ("NVDA", "NVIDIA"), ("MSFT", "Microsoft"),
    ("GOOGL", "Alphabet"), ("AMD", "AMD"),
]

# ----------------------------------------------------------------------------
# ROW 0 — quick-access grid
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
                st.rerun()

vspace(SPACE_MD)

# ----------------------------------------------------------------------------
# ROW 1 — controls
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    ctrl_left, ctrl_right = st.columns(2, gap="large")
    with ctrl_left:
        st.markdown('<div class="stockley-card-label">Stock ticker</div>', unsafe_allow_html=True)
        selected_symbol = st.pills(
            "Stock ticker", options=symbol_list, default=symbol_list[0],
            selection_mode="single", label_visibility="collapsed", key="ticker_pills",
        )
    with ctrl_right:
        st.markdown('<div class="stockley-card-label">Time horizon</div>', unsafe_allow_html=True)
        horizon_label = st.pills(
            "Time horizon", options=list(TIME_HORIZONS.keys()), default="6 Months",
            selection_mode="single", label_visibility="collapsed",
        )

vspace(SPACE_MD)

selected_symbol = selected_symbol or symbol_list[0]
# Persist so Forecast/Performance pages pick up the same stock automatically.
st.session_state["selected_symbol"] = selected_symbol

horizon_label = horizon_label or "6 Months"
days = TIME_HORIZONS[horizon_label]

detail = fetch_stock_detail(selected_symbol, days)
prediction = fetch_prediction(selected_symbol)
prices = detail["prices"]

if not prices:
    st.warning("No historical price data for this stock yet.")
    st.stop()

df = pd.DataFrame(prices)
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)

last_price = detail.get("last_price")
pct_change = None
if len(df) >= 2:
    change = df["close"].iloc[-1] - df["close"].iloc[-2]
    pct_change = (change / df["close"].iloc[-2]) * 100

day_high = df["high"].iloc[-1]
day_low = df["low"].iloc[-1]
avg_volume = int(df["volume"].tail(10).mean())

# ----------------------------------------------------------------------------
# ROW 2 — stat cards
# ----------------------------------------------------------------------------
c1, c2, c3, c4, c5 = st.columns(5, gap="medium")
with c1:
    stat_card("Last Price", f"₹{last_price:,.2f}" if last_price else "N/A", pct_change)
with c2:
    stat_card("Day Range", f"₹{day_low:,.2f} – ₹{day_high:,.2f}")
with c3:
    stat_card("Avg Volume (10d)", f"{avg_volume:,}")
with c4:
    stat_card("Sector", detail.get("sector") or "N/A")
with c5:
    if prediction:
        stat_card("Predicted Next Close", f"₹{prediction['predicted_next_close']:,.2f}",
                   prediction["predicted_change_pct"])
    else:
        with st.container(border=True):
            card_marker()
            st.markdown(
                '<div class="stat-label">Predicted Next Close</div>'
                '<div class="stat-value" style="font-size:15px; font-family:inherit; color:'
                f'{SUBTEXT};">Model not trained yet</div>',
                unsafe_allow_html=True,
            )

vspace(SPACE_MD)

# ----------------------------------------------------------------------------
# ROW 3 — chart card (with TradingView link in the header)
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    label_col, link_col = st.columns([4, 1])
    with label_col:
        st.markdown(
            f'<div class="stockley-card-label">{selected_symbol} — {name_by_symbol.get(selected_symbol, "")} '
            f"· last {len(df)} trading days</div>",
            unsafe_allow_html=True,
        )
    with link_col:
        render_tradingview_link(selected_symbol)

    candle_data = [
        {"time": row.date.strftime("%Y-%m-%d"), "open": row.open,
         "high": row.high, "low": row.low, "close": row.close}
        for row in df.itertuples()
    ]
    volume_data = [
        {"time": row.date.strftime("%Y-%m-%d"), "value": row.volume,
         "color": GREEN if row.close >= row.open else RED}
        for row in df.itertuples()
    ]

    chart_options = {
        "height": 650,
        "layout": {"background": {"type": "solid", "color": PANEL}, "textColor": SUBTEXT},
        "grid": {"vertLines": {"color": GRID_LINE}, "horzLines": {"color": GRID_LINE}},
        "rightPriceScale": {"borderColor": BORDER},
        "timeScale": {"borderColor": BORDER},
        "crosshair": {"mode": 0},
    }
    volume_options = {
        "height": 160,
        "layout": {"background": {"type": "solid", "color": PANEL}, "textColor": SUBTEXT},
        "grid": {"vertLines": {"color": GRID_LINE}, "horzLines": {"color": GRID_LINE}},
        "rightPriceScale": {"borderColor": BORDER},
        "timeScale": {"borderColor": BORDER, "visible": True},
    }

    candlestick_series = {
        "type": "Candlestick", "data": candle_data,
        "options": {
            "upColor": GREEN, "downColor": RED, "borderVisible": False,
            "wickUpColor": GREEN, "wickDownColor": RED,
        },
    }
    if prediction:
        candlestick_series["priceLines"] = [{
            "price": prediction["predicted_next_close"],
            "color": ACCENT, "lineWidth": 2, "lineStyle": 2,
            "axisLabelVisible": True, "title": "Predicted",
        }]

    renderLightweightCharts(
        [
            {"chart": chart_options, "series": [candlestick_series]},
            {"chart": volume_options, "series": [{"type": "Histogram", "data": volume_data,
                                                    "options": {"priceFormat": {"type": "volume"}}}]},
        ],
        key=f"chart-{selected_symbol}-{days}",
    )

vspace(SPACE_MD)

# ----------------------------------------------------------------------------
# ROW 3b — TradingView embedded widget
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    st.markdown(f'<div class="stockley-card-label">{selected_symbol} — Live (TradingView)</div>', unsafe_allow_html=True)
    render_tradingview_widget(selected_symbol, height=400)

vspace(SPACE_MD)

# ----------------------------------------------------------------------------
# ROW — Peer comparison
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    st.markdown('<div class="stockley-card-label">Peer Comparison — Normalized % Change</div>', unsafe_allow_html=True)
    default_peers = [sym for sym, _ in QUICK_ACCESS if sym in symbol_list][:5]
    compare_symbols = st.multiselect(
        "Stocks to compare", options=symbol_list, default=default_peers, label_visibility="collapsed",
    )
    if len(compare_symbols) < 2:
        st.caption("Pick at least 2 stocks to compare.")
    else:
        normalized_series = {}
        for sym in compare_symbols:
            try:
                peer_detail = fetch_stock_detail(sym, days)
            except requests.exceptions.RequestException:
                continue
            peer_prices = peer_detail.get("prices", [])
            if len(peer_prices) < 2:
                continue
            peer_df = pd.DataFrame(peer_prices)
            peer_df["date"] = pd.to_datetime(peer_df["date"])
            peer_df = peer_df.sort_values("date")
            base_close = peer_df["close"].iloc[0]
            normalized_series[sym] = pd.Series(
                (peer_df["close"].values / base_close - 1) * 100, index=peer_df["date"].values,
            )
        if normalized_series:
            compare_df = pd.DataFrame(normalized_series)
            st.line_chart(compare_df, height=380)
            st.caption(f"Rebased to 0% at the start of the selected {horizon_label.lower()} window.")
        else:
            st.caption("No data available for the selected stocks.")

vspace(SPACE_MD)

# ----------------------------------------------------------------------------
# ROW — Market Movers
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

vspace(SPACE_MD)

with st.expander("View raw data"):
    st.dataframe(df.sort_values("date", ascending=False), use_container_width=True)