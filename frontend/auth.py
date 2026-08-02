"""
Sidebar auth widget: login/register forms, JWT stored in st.session_state,
visible on every page since app.py calls render_auth_sidebar() before nav.run().

Confirmed against the actual routes/auth.py:
  POST /api/auth/register  JSON body: {"email": ..., "password": ...} -> 201 UserOut
  POST /api/auth/login     FORM-ENCODED body (OAuth2PasswordRequestForm):
                            fields are "username" (holds the email) and "password"
                            -- NOT JSON, despite email-based login. This is the
                            OAuth2 spec's field naming, not a bug.
                            response: {"access_token": ..., "token_type": "bearer"}
  GET  /api/auth/me        Bearer-protected, returns UserOut -- useful to verify
                            a stored token is still valid.
"""
import requests
import streamlit as st

from data import API_BASE

ACCENT = "#00E5FF"
RED = "#FF4D6D"


def is_logged_in() -> bool:
    return bool(st.session_state.get("auth_token"))


def get_auth_headers() -> dict:
    """Attach to any request that hits a protected endpoint, e.g.:
    requests.get(url, headers=get_auth_headers())"""
    token = st.session_state.get("auth_token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def fetch_current_user() -> dict | None:
    """Hits GET /api/auth/me with the stored token. Returns None if there's
    no token or it's no longer valid (expired/revoked) -- callers can use
    this to detect a stale session rather than trusting session_state blindly."""
    if not is_logged_in():
        return None
    try:
        resp = requests.get(f"{API_BASE}/auth/me", headers=get_auth_headers(), timeout=10)
        if resp.status_code != 200:
            return None
        return resp.json()
    except requests.exceptions.RequestException:
        return None


def _login(email: str, password: str) -> tuple[bool, str]:
    try:
        # OAuth2PasswordRequestForm expects form-encoded data, not JSON --
        # requests sets the correct Content-Type automatically when `data`
        # is a dict. The field is called "username" per the OAuth2 spec
        # even though we're passing an email into it.
        resp = requests.post(
            f"{API_BASE}/auth/login",
            data={"username": email, "password": password},
            timeout=10,
        )
        if resp.status_code != 200:
            detail = resp.json().get("detail", "Login failed") if resp.content else "Login failed"
            return False, detail
        data = resp.json()
        token = data.get("access_token")
        if not token:
            return False, "Login succeeded but no access_token in response -- check the response shape."
        st.session_state["auth_token"] = token
        st.session_state["auth_email"] = email
        return True, ""
    except requests.exceptions.RequestException as e:
        return False, f"Couldn't reach the backend: {e}"


def _register(email: str, password: str) -> tuple[bool, str]:
    try:
        resp = requests.post(
            f"{API_BASE}/auth/register",
            json={"email": email, "password": password},
            timeout=10,
        )
        if resp.status_code not in (200, 201):
            detail = resp.json().get("detail", "Registration failed") if resp.content else "Registration failed"
            return False, detail
        return True, ""
    except requests.exceptions.RequestException as e:
        return False, f"Couldn't reach the backend: {e}"


def render_auth_sidebar():
    with st.sidebar:
        st.markdown("---")

        if is_logged_in():
            st.markdown(
                f'<div class="auth-status">✓ Logged in as {st.session_state.get("auth_email", "")}</div>',
                unsafe_allow_html=True,
            )
            if st.button("Log out", use_container_width=True):
                st.session_state.pop("auth_token", None)
                st.session_state.pop("auth_email", None)
                st.rerun()
            return

        st.markdown('<div class="stockley-card-label">Account</div>', unsafe_allow_html=True)
        tab_login, tab_register = st.tabs(["Log in", "Register"])

        with tab_login:
            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email", key="login_email")
                password = st.text_input("Password", type="password", key="login_password")
                submitted = st.form_submit_button("Log in", use_container_width=True)
            if submitted:
                if not email or not password:
                    st.warning("Enter both email and password.")
                else:
                    ok, error = _login(email, password)
                    if ok:
                        st.rerun()
                    else:
                        st.error(error)

        with tab_register:
            with st.form("register_form", clear_on_submit=False):
                reg_email = st.text_input("Email", key="register_email")
                reg_password = st.text_input("Password", type="password", key="register_password")
                reg_submitted = st.form_submit_button("Create account", use_container_width=True)
            if reg_submitted:
                if not reg_email or not reg_password:
                    st.warning("Enter both email and password.")
                else:
                    ok, error = _register(reg_email, reg_password)
                    if ok:
                        st.success("Account created — log in above.")
                    else:
                        st.error(error)