import streamlit as st
from requests import Session
import pandas as pd

from services.get_headers import get_headers, api_get, api_post, api_request
import requests


# Función para mostrar los datos del usuario
def user_data():
    st.title("Datos del usuario")

    res = api_get("user_data")

    if res:
        df = pd.DataFrame(res.json())
        st.dataframe(df)

# Función para mostrar el perfil de trabajo del usuario
def work_profile():
    headers = get_headers()

    if not headers:
        st.warning("No autenticado")
        return

    res = api_get("work_profile")
    if res.status_code == 200:
        df = pd.DataFrame(res.json())
        st.dataframe(df)
    else:
        st.error("Error o no autorizado")

# Función para mostrar las tareas fijas del usuario
def fixed_tasks():
    headers = get_headers()

    if not headers:
        st.warning("No autenticado")
        return

    res = api_get("fixed_tasks")
    if res.status_code == 200:
        df = pd.DataFrame(res.json())
        st.dataframe(df)
    else:
        st.error("Error o no autorizado")