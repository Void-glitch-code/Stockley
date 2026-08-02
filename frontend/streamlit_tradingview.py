"""
TradingView integration: a quick "Open in TradingView" link, and the
embedded free Symbol Overview widget (no API key required).

Exchange mapping note: your DB stores India-listed symbols with a .NS/.BSE
suffix (e.g. "RELIANCE.NS") but global symbols with no suffix (e.g. "AAPL").
TradingView needs an explicit EXCHANGE:TICKER format, so:
  - .NS  -> NSE:TICKER
  - .BSE -> BSE:TICKER
  - no suffix -> looked up in GLOBAL_EXCHANGE_OVERRIDES, else defaults to
    NASDAQ:TICKER. Your current quick-access global stocks (AAPL, NVDA,
    MSFT, GOOGL, AMD) are all NASDAQ-listed so this default is correct
    today -- if you add NYSE-listed stocks later (e.g. "JPM", "DIS"),
    add them to GLOBAL_EXCHANGE_OVERRIDES or the link/widget will silently
    point at the wrong exchange.

Widget schema is per TradingView's current docs (as of this writing) at
https://www.tradingview.com/widget-docs/widgets/charts/symbol-overview/ --
if the embedded widget stops rendering after a TradingView-side change,
that page has the current option list.

Usage in app.py:

    from streamlit_tradingview import render_tradingview_link, render_tradingview_widget

    render_tradingview_link(selected_symbol)     # small pill link, opens in new tab
    render_tradingview_widget(selected_symbol)    # embedded live mini-chart
"""
import json
import streamlit as st
import streamlit.components.v1 as components

ACCENT = "#00E5FF"

# Extend this as you add non-NASDAQ global stocks.
GLOBAL_EXCHANGE_OVERRIDES = {
    "AAPL": "NASDAQ",
    "NVDA": "NASDAQ",
    "MSFT": "NASDAQ",
    "GOOGL": "NASDAQ",
    "AMD": "NASDAQ",
}
DEFAULT_GLOBAL_EXCHANGE = "NASDAQ"


def to_tradingview_symbol(symbol: str) -> str:
    """Converts an internal symbol (e.g. 'RELIANCE.NS', 'AAPL') to
    TradingView's 'EXCHANGE:TICKER' format (e.g. 'NSE:RELIANCE', 'NASDAQ:AAPL')."""
    if symbol.endswith(".NS"):
        return f"NSE:{symbol[:-3]}"
    if symbol.endswith(".BSE"):
        return f"BSE:{symbol[:-4]}"
    exchange = GLOBAL_EXCHANGE_OVERRIDES.get(symbol, DEFAULT_GLOBAL_EXCHANGE)
    return f"{exchange}:{symbol}"


def tradingview_link(symbol: str) -> str:
    tv_symbol = to_tradingview_symbol(symbol)
    exchange, ticker = tv_symbol.split(":")
    return f"https://www.tradingview.com/symbols/{exchange}-{ticker}/"


def render_tradingview_link(symbol: str, label: str = "Open in TradingView ↗"):
    """Small pill-style link, styled to match the dashboard's existing badges."""
    url = tradingview_link(symbol)
    st.markdown(
        f'<a href="{url}" target="_blank" rel="noopener noreferrer" '
        f'style="display:inline-block; padding:6px 14px; border-radius:999px; '
        f'border:1px solid {ACCENT}; color:{ACCENT}; text-decoration:none; '
        f"font-family:'JetBrains Mono', ui-monospace, monospace; font-size:12px; "
        f'font-weight:600;">{label}</a>',
        unsafe_allow_html=True,
    )


def render_tradingview_widget(symbol: str, height: int = 400, theme: str = "dark"):
    """Embeds TradingView's free Symbol Overview widget via components.html()
    (st.markdown can't execute the required <script> tag)."""
    tv_symbol = to_tradingview_symbol(symbol)

    config = {
        "symbols": [[symbol, f"{tv_symbol}|1D"]],
        "chartOnly": False,
        "width": "100%",
        "height": height,
        "locale": "en",
        "colorTheme": theme,
        "isTransparent": True,
        "autosize": True,
        "showVolume": False,
        "showMA": False,
        "hideDateRanges": False,
        "hideMarketStatus": True,
        "hideSymbolLogo": False,
        "scalePosition": "right",
        "scaleMode": "Normal",
        "fontFamily": "-apple-system, BlinkMacSystemFont, Trebuchet MS, Roboto, Ubuntu, sans-serif",
        "fontSize": "11",
        "noTimeScale": False,
        "valuesTracking": "1",
        "changeMode": "price-and-percent",
        "chartType": "area",
        "maLineColor": ACCENT,
        "maLineWidth": 1,
        "maLength": 9,
        "headerFontSize": "medium",
        "lineWidth": 2,
        "lineType": 0,
        "dateRanges": ["1d|1", "1m|30", "3m|60", "12m|1D", "60m|1W", "all|1M"],
    }

    html = f"""
    <html>
    <head>
      <style>
        html, body {{ background-color: transparent; margin: 0; padding: 0; }}
      </style>
    </head>
    <body>
      <div class="tradingview-widget-container" style="height:{height}px; width:100%;">
        <div class="tradingview-widget-container__widget"></div>
        <script type="text/javascript"
          src="https://s3.tradingview.com/external-embedding/embed-widget-symbol-overview.js" async>
        {json.dumps(config)}
        </script>
      </div>
    </body>
    </html>
    """
    components.html(html, height=height + 20, scrolling=False)
