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

def api_put(enpoint,payload):
    return api_request("PUT", enpoint, json=payload)

def get_status_style(status):
    return {
        "Pendiente": {"bg": "#FFF3CD", "border": "#FFC107"},
        "Completada": {"bg": "#D4EDDA", "border": "#28A745"},
        "No realizada": {"bg": "#F8D7DA", "border": "#DC3545"},
    }.get(status, {"bg": "#E2E3E5", "border": "#6C757D"})

def time_to_minutes(t):
    h, m, s = map(int, t.split(":"))
    return h * 60 + m


def get_priority_style(priority):
    return {
        "Alta": {"color": "#ef4444", "bg": "#1f2937"},
        "Media": {"color": "#f59e0b", "bg": "#1f2937"},
        "Baja": {"color": "#10b981", "bg": "#1f2937"}
    }.get(priority, {"color": "#6b7280", "bg": "#1f2937"})