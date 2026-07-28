"""
Fan chart component for the Streamlit dashboard. Call
render_forecast_fan_chart(symbol) wherever your dashboard already shows the
existing next-day prediction / candlestick chart for a selected stock.

Requires: pip install plotly requests (if not already installed)
"""
import requests
import plotly.graph_objects as go
import streamlit as st


def render_forecast_fan_chart(symbol: str, api_base_url: str = "http://localhost:8000"):
    resp = requests.get(f"{api_base_url}/api/stocks/{symbol}/forecast")

    if resp.status_code != 200:
        detail = resp.json().get("detail", "unknown error") if resp.content else "unknown error"
        st.warning(f"Forecast unavailable for {symbol}: {detail}")
        return

    data = resp.json()
    last_close = data["last_close"]
    last_date = data["last_date"]
    points = data["points"]

    if not points:
        st.warning(f"No forecast horizons available for {symbol}.")
        return

    # x-axis: day 0 = last known close, then each trained horizon
    x = [0] + [p["horizon_days"] for p in points]
    y_mid = [last_close] + [p["predicted_price"] for p in points]
    y_lower = [last_close] + [p["lower_bound"] for p in points]
    y_upper = [last_close] + [p["upper_bound"] for p in points]

    fig = go.Figure()

    # Shaded confidence band (widens with horizon)
    fig.add_trace(go.Scatter(
        x=x + x[::-1], y=y_upper + y_lower[::-1],
        fill="toself", fillcolor="rgba(99, 110, 250, 0.15)",
        line=dict(color="rgba(255,255,255,0)"),
        hoverinfo="skip", showlegend=True, name="Confidence band",
    ))

    # Predicted path
    fig.add_trace(go.Scatter(
        x=x, y=y_mid, mode="lines+markers",
        line=dict(color="#636efa", width=2),
        name="Predicted price",
    ))

    # Anchor point (today)
    fig.add_trace(go.Scatter(
        x=[0], y=[last_close], mode="markers",
        marker=dict(size=10, color="#00cc96"),
        name=f"Last close ({last_date})",
    ))

    fig.update_layout(
        title=f"{symbol} — Forecast (uncertainty widens with horizon)",
        xaxis_title="Trading days ahead",
        yaxis_title="Price",
        template="plotly_dark",
        hovermode="x unified",
    )

    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "The band widens further out because forecast confidence genuinely "
        "decreases with horizon — this mirrors the walk-forward backtest "
        "finding that there's no reliable single-stock edge in daily OHLCV "
        "history, and is itself part of the educational point of this tool."
    )