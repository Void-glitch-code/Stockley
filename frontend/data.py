"""
Shared, cached fetchers for the FastAPI backend. Import from every page
instead of redefining these per-page -- keeps caching consistent and means
a backend URL/route change only needs updating in one place.
"""
import requests
import streamlit as st

API_BASE = "http://localhost:8000/api"


@st.cache_data(ttl=300)
def fetch_stocks():
    resp = requests.get(f"{API_BASE}/stocks", timeout=10)
    resp.raise_for_status()
    return resp.json()


@st.cache_data(ttl=300)
def fetch_stock_detail(symbol: str, days: int):
    resp = requests.get(f"{API_BASE}/stocks/{symbol}", params={"days": days}, timeout=10)
    resp.raise_for_status()
    return resp.json()


@st.cache_data(ttl=300)
def fetch_prediction(symbol: str):
    """Returns None if no model is trained yet for this symbol, instead of crashing."""
    try:
        resp = requests.get(f"{API_BASE}/predict/{symbol}", timeout=10)
        if resp.status_code == 503:
            return None
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException:
        return None


@st.cache_data(ttl=300)
def fetch_trending():
    try:
        resp = requests.get(f"{API_BASE}/market/trending", timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException:
        return None


@st.cache_data(ttl=300)
def fetch_forecast(symbol: str):
    try:
        resp = requests.get(f"{API_BASE}/stocks/{symbol}/forecast", timeout=10)
        if resp.status_code in (404, 422):
            return None
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException:
        return None


@st.cache_data(ttl=300)
def fetch_performance(symbol: str):
    try:
        resp = requests.get(f"{API_BASE}/stocks/{symbol}/performance", timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException:
        return None


@st.cache_data(ttl=300)
def fetch_quick_stats(symbol: str):
    """Last price + 1-day % change for a quick-access tile, from a small
    5-day window rather than the full detail fetch used by the main chart."""
    try:
        d = fetch_stock_detail(symbol, 5)
    except requests.exceptions.RequestException:
        return None
    day_prices = d.get("prices", [])
    last_price = d.get("last_price") or (day_prices[-1]["close"] if day_prices else None)
    pct = None
    if len(day_prices) >= 2:
        pct = (day_prices[-1]["close"] - day_prices[-2]["close"]) / day_prices[-2]["close"] * 100
    return {"last_price": last_price, "pct_change": pct}


def get_selected_symbol(default_index: int = 0) -> str | None:
    """Reads the ticker chosen on the Dashboard page from session_state, with
    a fallback selector for anyone landing directly on a non-Dashboard page.
    Every page that needs a symbol should call this rather than assuming
    Dashboard already ran this session."""
    try:
        stocks = fetch_stocks()
    except requests.exceptions.RequestException:
        st.error("Can't reach the backend at http://localhost:8000.")
        return None
    if not stocks:
        st.warning("No stocks found in the database yet.")
        return None

    symbol_list = [s["symbol"] for s in stocks]
    current = st.session_state.get("selected_symbol")

    if current not in symbol_list:
        current = symbol_list[default_index]

    chosen = st.selectbox("Stock", options=symbol_list, index=symbol_list.index(current))
    st.session_state["selected_symbol"] = chosen
    return chosen