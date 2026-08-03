"""
pages/forecast.py — the full stock deep-dive: ticker/horizon controls,
stat cards, candlestick + volume chart, TradingView link/widget, the
multi-horizon forecast fan chart, and peer comparison. Dashboard stays
lightweight (welcome + quick access + market movers); this page is where
all the per-stock detail lives.
"""
import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from streamlit_lightweight_charts import renderLightweightCharts

from theme import (
    vspace, card_marker, stat_card, format_price,
    SPACE_MD, SPACE_LG, PANEL, SUBTEXT, BORDER, GREEN, RED, ACCENT, GRID_LINE, BG,
)
from data import fetch_stocks, fetch_stock_detail, fetch_prediction, fetch_forecast
from streamlit_tradingview import render_tradingview_link, render_tradingview_widget

st.markdown(
    """
    <div class="stockley-header">
        <span class="stockley-icon">🔮</span>
        <div>
            <div class="stockley-title" style="font-size:26px;">Forecast</div>
            <div class="stockley-caption">Chart, live view, multi-horizon forecast, and peer comparison for any stock.</div>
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
# ROW 1 — controls
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    ctrl_left, ctrl_right = st.columns(2, gap="large")
    with ctrl_left:
        st.markdown('<div class="stockley-card-label">Stock ticker</div>', unsafe_allow_html=True)
        default_symbol = st.session_state.get("selected_symbol", symbol_list[0])
        if default_symbol not in symbol_list:
            default_symbol = symbol_list[0]
        selected_symbol = st.pills(
            "Stock ticker", options=symbol_list, default=default_symbol,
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
# ROW 4 — forecast fan chart
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    st.markdown(
        f'<div class="stockley-card-label">{selected_symbol} — Forecast · uncertainty widens with horizon</div>',
        unsafe_allow_html=True,
    )

    forecast = fetch_forecast(selected_symbol)

    if not forecast:
        st.markdown(
            f'<div class="stat-value" style="font-size:15px; font-family:inherit; color:{SUBTEXT};">'
            f"Forecast models not trained yet for {selected_symbol}. "
            f"Run <code>python -m app.ml.train_forecast</code>.</div>",
            unsafe_allow_html=True,
        )
    else:
        last_close = forecast["last_close"]
        last_date = forecast["last_date"]
        points = forecast["points"]

        x = [0] + [p["horizon_days"] for p in points]
        y_mid = [last_close] + [p["predicted_price"] for p in points]
        y_lower = [last_close] + [p["lower_bound"] for p in points]
        y_upper = [last_close] + [p["upper_bound"] for p in points]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=x + x[::-1], y=y_upper + y_lower[::-1],
            fill="toself", fillcolor="rgba(0,229,255,0.12)",
            line=dict(color="rgba(255,255,255,0)"),
            hoverinfo="skip", showlegend=True, name="Confidence band",
        ))
        fig.add_trace(go.Scatter(
            x=x, y=y_mid, mode="lines+markers",
            line=dict(color=ACCENT, width=2), marker=dict(size=6, color=ACCENT),
            name="Predicted price",
        ))
        fig.add_trace(go.Scatter(
            x=[0], y=[last_close], mode="markers",
            marker=dict(size=11, color=GREEN, line=dict(width=2, color=BG)),
            name=f"Last close ({last_date})",
        ))
        fig.update_layout(
            height=420,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=SUBTEXT, family="JetBrains Mono, ui-monospace, monospace"),
            xaxis=dict(title="Trading days ahead", gridcolor=GRID_LINE, zerolinecolor=GRID_LINE, color=SUBTEXT),
            yaxis=dict(
                title="Price", gridcolor=GRID_LINE, zerolinecolor=GRID_LINE, color=SUBTEXT,
                tickprefix="₹" if selected_symbol.endswith((".NS", ".BSE")) else "$",
            ),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, bgcolor="rgba(0,0,0,0)"),
            hovermode="x unified",
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.caption(
            "The band widens further out because forecast confidence genuinely "
            "decreases with horizon — this mirrors the walk-forward backtest "
            "finding that there's no reliable single-stock edge in daily OHLCV "
            "history, and is itself part of the educational point of this tool."
        )

vspace(SPACE_MD)

# ----------------------------------------------------------------------------
# ROW 5 — Peer comparison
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

with st.expander("View raw data"):
    st.dataframe(df.sort_values("date", ascending=False), use_container_width=True)