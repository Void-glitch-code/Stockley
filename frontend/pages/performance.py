"""
pages/performance.py — dedicated page for the performance stats panel.
"""
import streamlit as st

from theme import vspace, card_marker, format_price, SPACE_LG, SPACE_MD, TEXT, SUBTEXT, ACCENT, GREEN, RED
from data import get_selected_symbol, fetch_performance

st.markdown(
    """
    <div class="stockley-header">
        <span class="stockley-icon">📈</span>
        <div>
            <div class="stockley-title" style="font-size:26px;">Performance</div>
            <div class="stockley-caption">Trailing returns, rolling volatility, and 52-week range.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
vspace(SPACE_LG)

with st.container(border=True):
    card_marker()
    selected_symbol = get_selected_symbol()

vspace(SPACE_MD)

if not selected_symbol:
    st.stop()

with st.container(border=True):
    card_marker()
    st.markdown(f'<div class="stockley-card-label">{selected_symbol} — Performance</div>', unsafe_allow_html=True)

    perf = fetch_performance(selected_symbol)

    if not perf:
        st.markdown(
            f'<div class="stat-value" style="font-size:15px; font-family:inherit; color:{SUBTEXT};">'
            f"Performance data unavailable.</div>",
            unsafe_allow_html=True,
        )
        st.stop()

    horizon_order = ["1W", "1M", "3M", "6M", "YTD", "1Y"]
    cols = st.columns(6, gap="medium")
    for col, label in zip(cols, horizon_order):
        point = perf["returns"].get(label)
        with col:
            st.markdown(f'<div class="stat-label">{label}</div>', unsafe_allow_html=True)
            if point and point.get("pct_change") is not None:
                pct = point["pct_change"]
                cls = "badge-green" if pct > 0 else ("badge-red" if pct < 0 else "badge-flat")
                arrow = "↑" if pct > 0 else ("↓" if pct < 0 else "•")
                st.markdown(
                    f'<span class="stat-badge {cls}" style="font-size:14px;">{arrow} {abs(pct):.2f}%</span>',
                    unsafe_allow_html=True,
                )
            else:
                note = (point or {}).get("note", "N/A")
                st.markdown(
                    f'<span class="stat-badge badge-flat" style="opacity:0.5;" title="{note}">N/A</span>',
                    unsafe_allow_html=True,
                )

    vspace(SPACE_MD)

    vol_left, vol_right = st.columns(2, gap="large")
    for col, label in zip((vol_left, vol_right), ["1M", "3M"]):
        vol = perf["volatility"].get(label)
        with col:
            st.markdown(f'<div class="stat-label">Volatility ({label}, annualized)</div>', unsafe_allow_html=True)
            if vol and vol.get("annualized_pct") is not None:
                st.markdown(
                    f'<div class="stat-value" style="font-size:22px;">{vol["annualized_pct"]:.2f}%</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="stat-value" style="font-size:15px; font-family:inherit; '
                    f'color:{SUBTEXT};">N/A</div>',
                    unsafe_allow_html=True,
                )

    fw = perf.get("fifty_two_week")
    if fw:
        vspace(SPACE_MD)
        st.markdown('<div class="stat-label">52-Week Range</div>', unsafe_allow_html=True)
        pos = max(0, min(100, fw["position_pct"]))
        st.markdown(
            f"""
            <div style="position:relative; height:8px; border-radius:4px;
                        background:linear-gradient(90deg, {RED}, {ACCENT}, {GREEN}); margin:14px 0 8px 0;">
                <div style="position:absolute; left:{pos}%; top:-6px; width:3px; height:20px;
                            background:{TEXT}; border-radius:2px; transform:translateX(-1.5px);"></div>
            </div>
            <div style="display:flex; justify-content:space-between; font-family:'JetBrains Mono',
                        ui-monospace, monospace; color:{SUBTEXT}; font-size:12px;">
                <span>{format_price(selected_symbol, fw["low"])}</span>
                <span>Current: {format_price(selected_symbol, fw["current"])}</span>
                <span>{format_price(selected_symbol, fw["high"])}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )