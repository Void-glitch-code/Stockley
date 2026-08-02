"""
Watchlist API calls -- kept separate from data.py because these carry the
Bearer token and mutate per-user state, so they deliberately aren't
st.cache_data'd the way the public fetchers in data.py are (caching would
serve stale results right after an add/remove).
"""
import requests
from data import API_BASE
from auth import get_auth_headers


def fetch_watchlist():
    """Returns None on auth failure or network error (caller should treat
    None as 'show a warning', distinct from an empty list which is a valid
    'no items yet' state)."""
    try:
        resp = requests.get(f"{API_BASE}/watchlist", headers=get_auth_headers(), timeout=10)
        if resp.status_code == 401:
            return None
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException:
        return None


def add_to_watchlist(symbol: str) -> tuple[bool, str]:
    try:
        resp = requests.post(
            f"{API_BASE}/watchlist", json={"symbol": symbol},
            headers=get_auth_headers(), timeout=10,
        )
        if resp.status_code == 201:
            return True, ""
        detail = resp.json().get("detail", "Could not add to watchlist") if resp.content else "Could not add to watchlist"
        return False, detail
    except requests.exceptions.RequestException as e:
        return False, f"Couldn't reach the backend: {e}"


def remove_from_watchlist(symbol: str) -> tuple[bool, str]:
    try:
        resp = requests.delete(f"{API_BASE}/watchlist/{symbol}", headers=get_auth_headers(), timeout=10)
        if resp.status_code == 204:
            return True, ""
        detail = resp.json().get("detail", "Could not remove from watchlist") if resp.content else "Could not remove from watchlist"
        return False, detail
    except requests.exceptions.RequestException as e:
        return False, f"Couldn't reach the backend: {e}"