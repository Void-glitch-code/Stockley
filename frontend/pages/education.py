"""
pages/education.py — placeholder for the education layer (glossary,
"how to start investing in India" primer, the no-edge -> diversification
narrative, and the risk-profile quiz). Not built yet -- this just gives
the nav entry a landing spot so the navigation structure is complete.
"""
import streamlit as st

from theme import vspace, card_marker, SPACE_LG, SPACE_MD, SUBTEXT

st.markdown(
    """
    <div class="stockley-header">
        <span class="stockley-icon">🎓</span>
        <div>
            <div class="stockley-title" style="font-size:26px;">Learn</div>
            <div class="stockley-caption">Glossary, investing basics, and what the ML results actually mean.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
vspace(SPACE_LG)

with st.container(border=True):
    card_marker()
    st.markdown(
        f'<div class="stat-value" style="font-size:16px; font-family:inherit; color:{SUBTEXT};">'
        f"Coming soon — glossary, the India investing primer, the "
        f"no-reliable-edge → diversification narrative, and the risk-profile quiz "
        f"land here.</div>",
        unsafe_allow_html=True,
    )