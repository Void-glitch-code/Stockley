"""
Stockley — multipage entrypoint.

Run with: streamlit run app.py
Requires: streamlit >= 1.36 (for st.navigation / st.Page). If `st.navigation`
isn't found, run `pip install --upgrade streamlit`.

File layout expected alongside this file:
    app.py                 <- this file
    theme.py
    data.py
    auth.py
    pages/
        dashboard.py
        forecast.py
        performance.py
        education.py
"""
import streamlit as st

from theme import inject_css
from auth import render_auth_sidebar

st.set_page_config(page_title="Stockley", page_icon="📈", layout="wide")
inject_css()

pages = [
    st.Page("pages/dashboard.py", title="Dashboard", icon="📊", default=True),
    st.Page("pages/forecast.py", title="Forecast", icon="🔮"),
    st.Page("pages/performance.py", title="Performance", icon="📈"),
    st.Page("pages/watchlist.py", title="Watchlist", icon="⭐"),
    st.Page("pages/education.py", title="Learn", icon="🎓"),
]

nav = st.navigation(pages)

# Auth widget lives in the sidebar on every page, above the page-nav list
# Streamlit renders automatically for st.navigation.
render_auth_sidebar()

nav.run()