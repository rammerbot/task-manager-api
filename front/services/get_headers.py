import streamlit as st
import requests


def get_headers():
    token = st.session_state.get("token")

    if not token:
        return None

    return {
        "Authorization": f"Bearer {token}"
    }


BASE_URL = "http://localhost:8000/api"


def get_headers():
    token = st.session_state.get("token")

    if not token:
        return None

    return {
        "Authorization": f"Bearer {token}"
    }


def handle_response(res):
    if res.status_code == 401:
        st.session_state.token = None
        st.error("Sesión expirada. Inicia sesión nuevamente.")
        return None

    if res.status_code >= 400:
        try:
            error = res.json()
        except:
            error = res.text

        st.error(f"Error {res.status_code}: {error}")
        return None

    return res


def api_request(method, endpoint, **kwargs):
    headers = get_headers()

    if not headers:
        st.warning("Debes iniciar sesión")
        return None

    url = f"{BASE_URL}/{endpoint}"

    try:
        res = requests.request(
            method,
            url,
            headers=headers,
            **kwargs
        )
    except Exception as e:
        st.error(f"Error de conexión: {e}")
        return None

    return handle_response(res)


# helpers
def api_get(endpoint):
    return api_request("GET", endpoint)


def api_post(endpoint, payload):
    return api_request("POST", endpoint, json=payload)