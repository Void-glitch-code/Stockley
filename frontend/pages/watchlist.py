"""
pages/watchlist.py — add/view/remove watchlist stocks. Gated behind login;
shows a prompt to log in (via the sidebar) rather than an error if not
authenticated.
"""
import streamlit as st

from theme import vspace, card_marker, format_price, SPACE_LG, SPACE_MD, SUBTEXT
from data import fetch_stocks
from auth import is_logged_in
from watchlist_api import fetch_watchlist, add_to_watchlist, remove_from_watchlist

st.markdown(
    """
    <div class="stockley-header">
        <span class="stockley-icon">⭐</span>
        <div>
            <div class="stockley-title" style="font-size:26px;">Watchlist</div>
            <div class="stockley-caption">Stocks you're tracking.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
vspace(SPACE_LG)

if not is_logged_in():
    with st.container(border=True):
        card_marker()
        st.markdown(
            f'<div class="stat-value" style="font-size:16px; font-family:inherit; color:{SUBTEXT};">'
            f"Log in from the sidebar to build a watchlist.</div>",
            unsafe_allow_html=True,
        )
    st.stop()

# ----------------------------------------------------------------------------
# Add a stock
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    st.markdown('<div class="stockley-card-label">Add a stock</div>', unsafe_allow_html=True)

    stocks = fetch_stocks()
    symbol_list = [s["symbol"] for s in stocks] if stocks else []

    add_col, btn_col = st.columns([4, 1])
    with add_col:
        symbol_to_add = st.selectbox("Stock", options=symbol_list, label_visibility="collapsed")
    with btn_col:
        if st.button("Add", use_container_width=True) and symbol_to_add:
            ok, err = add_to_watchlist(symbol_to_add)
            if ok:
                st.success(f"Added {symbol_to_add}")
                st.rerun()
            else:
                st.error(err)

vspace(SPACE_MD)

# ----------------------------------------------------------------------------
# Current watchlist
# ----------------------------------------------------------------------------
with st.container(border=True):
    card_marker()
    st.markdown('<div class="stockley-card-label">Your Watchlist</div>', unsafe_allow_html=True)

    items = fetch_watchlist()

    if items is None:
        st.warning("Your session may have expired — try logging in again from the sidebar.")
    elif not items:
        st.caption("Your watchlist is empty. Add a stock above.")
    else:
        for item in items:
            sym = item["symbol"]
            price_str = format_price(sym, item.get("last_price"))
            row_cols = st.columns([3, 2, 1])
            with row_cols[0]:
                st.markdown(
                    f'<div class="quick-ticker">{sym}</div>'
                    f'<div class="stockley-caption">{item.get("name") or ""}</div>',
                    unsafe_allow_html=True,
                )
            with row_cols[1]:
                st.markdown(f'<div class="stat-value" style="font-size:18px;">{price_str}</div>', unsafe_allow_html=True)
            with row_cols[2]:
                if st.button("Remove", key=f"remove_{sym}", use_container_width=True):
                    ok, err = remove_from_watchlist(sym)
                    if ok:
                        st.rerun()
                    else:
                        st.error(err)