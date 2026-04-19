from itertools import groupby
from datetime import datetime

import streamlit as st
from requests import Session
import pandas as pd

from services.get_headers import get_headers, api_get, api_put, get_status_style, get_priority_style, api_request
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
    st.title("📌 Mis Tareas")

    res = api_get("fixed_tasks")

    if not res:
        st.warning("No hay tareas")
        return

    tasks = res.json()

    if not tasks:
        st.info("No tienes tareas registradas")
        return

    # 🔹 ordenar por prioridad
    priority_order = {"Alta": 1, "Media": 2, "Baja": 3}
    tasks = sorted(tasks, key=lambda x: priority_order.get(x["priority"], 4))

    for task in tasks:

        style = get_priority_style(task["priority"])

        with st.container():

            st.markdown(f"""
            <div style="
                background-color: {style['bg']};
                border-left: 6px solid {style['color']};
                padding: 15px;
                border-radius: 12px;
                margin-bottom: 10px;
            ">
                <h4 style="margin:0;">{task['task_name']}</h4>
                <p style="margin:0;">
                    🎯 Prioridad: <b>{task['priority']}</b><br>
                    🔁 Frecuencia: {task['frecuency']}<br>
                    📝 {task['task_description']}
                </p>
            </div>
            """, unsafe_allow_html=True)

            col1, col2 = st.columns(2)

            # ✏️ EDITAR
            with col1:
                if st.button("✏️ Editar", key=f"edit_{task['id']}"):
                    st.session_state.edit_task_id = task["id"]
                    st.session_state.view = "edit"
                    st.rerun()

            # 🗑 ELIMINAR
            with col2:
                if st.button("🗑 Eliminar", key=f"delete_{task['id']}"):
                    res = api_request("DELETE", f"delete_tasks/{task['id']}")

                    if res and res.status_code == 200:
                        st.success("Tarea eliminada")
                        st.rerun()
                    else:
                        st.error("Error al eliminar")

# def get_schedule():
#     st.title("Mi Agenda")

#     res = api_get("schedule")

#     if not res:
#         return

#     tasks = res.json()

#     for task in tasks:
#         col1, col2, col3, col4 = st.columns([2,2,2,3])

#         col1.write(task["date"])
#         col2.write(f"{task['start_time']} - {task['end_time']}")
#         col3.write(task["status"])

#         with col4:
#             if st.button("✅ Completar", key=f"complete_{task['id']}"):
#                 api_put(
#                     f"schedule/{task['id']}/status",
#                     {"status": "Completada"}
#                 )
#                 st.rerun()

#             if st.button("❌ Fallar", key=f"fail_{task['id']}"):
#                 api_put(
#                     f"schedule/{task['id']}/status",
#                     {"status": "No realizada"}
#                 )
#                 st.rerun()

def get_schedule():

    st.title("📅 Agenda de Hoy")

    res = api_get("schedule")

    if not res:
        st.warning("No hay tareas")
        return

    tasks = res.json()

    today = datetime.today().date().isoformat()

    # 🔥 Filtrar SOLO hoy
    tasks_today = [t for t in tasks if t["date"] == today]

    if not tasks_today:
        st.info("No tienes tareas para hoy")
        return

    # 🔥 Ordenar por hora (ASCENDENTE)
    tasks_today = sorted(tasks_today, key=lambda x: x["start_time"])

    # 🔥 Render
    for task in tasks_today:

        style = get_status_style(task["status"])

        with st.container():

            # 🎨 Tarjeta visual
            st.markdown(f"""
            <div style="
                background-color: {style['bg']};
                border-left: 8px solid {style['border']};
                color: black;
                padding: 15px;
                border-radius: 12px;
                margin-bottom: 12px;
                box-shadow: 0px 2px 6px rgba(0,0,0,0.1);
            ">
                <h4 style="margin:0;">{task.get('task_name', 'Tarea')}</h4>
                <p style="margin:0;">
                    ⏰ {task['start_time']} - {task['end_time']} <br>
                    Estado: <b>{task['status']}</b>
                </p>
            </div>
            """, unsafe_allow_html=True)

            # ⚙️ Acciones
            col1, col2 = st.columns(2)

            # ✅ Completar
            with col1:
                if task["status"] != "Completada":
                    if st.button("✅ Completar", key=f"ok_{task['id']}"):
                        api_put(
                            f"schedule/{task['id']}/status",
                            {"status": "Completada"}
                        )
                        st.rerun()

            # ❌ Fallar
            with col2:
                if task["status"] != "No realizada":
                    if st.button("❌ No realizada", key=f"fail_{task['id']}"):
                        api_put(
                            f"schedule/{task['id']}/status",
                            {"status": "No realizada"}
                        )
                        st.rerun()

import pandas as pd
import streamlit as st

import streamlit as st
import pandas as pd

def metrics_dashboard():

    st.title("📊 Dashboard de Rendimiento")

    # =========================
    # 📅 MÉTRICAS DIARIAS
    # =========================
    daily = api_get("metrics/daily")

    if daily:
        data = daily.json()

        st.subheader("📅 Hoy")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total tareas", data["total_tasks"])
        col2.metric("✅ Completadas", data["completed"])
        col3.metric("❌ Falladas", data["failed"])
        col4.metric("⏳ Pendientes", data["pending"])

        # Barra de progreso
        st.progress(data["completion_rate"] / 100)

        st.caption(f"Cumplimiento: {data['completion_rate']}%")

    # =========================
    # 📊 MÉTRICAS SEMANALES
    # =========================
    weekly = api_get("metrics/weekly")

    if weekly:
        data = weekly.json()

        st.subheader("📊 Semana")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total", data["total_tasks"])
        col2.metric("Completadas", data["completed"])
        col3.metric("Falladas", data["failed"])

        st.progress(data["completion_rate"] / 100)
        st.caption(f"Cumplimiento semanal: {data['completion_rate']}%")

    # =========================
    # 📈 HISTÓRICO (TENDENCIA)
    # =========================
    history = api_get("metrics/history?days=7")

    if history:
        data = history.json()

        df = pd.DataFrame.from_dict(data, orient="index")
        df.index = pd.to_datetime(df.index)
        df = df.sort_index()

        st.subheader("📈 Tendencia últimos 7 días")

        st.line_chart(df["rate"])

        # Tabla limpia opcional
        with st.expander("Ver detalle"):
            df_display = df.copy()
            df_display["rate"] = df_display["rate"].astype(str) + "%"
            st.dataframe(df_display)


def recommendations_dashboard():
    st.title("🧠 Recomendaciones Inteligentes")

    res = api_get("recommendations")

    if not res:
        st.warning("No hay datos")
        return

    data = res.json()
    recs = data["recommendations"]

    for rec in recs:
        st.markdown(f"""
        <div style="
            background-color: #1f2937;
            padding: 15px;
            border-radius: 12px;
            margin-bottom: 10px;
            color: white;
            font-size: 16px;
        ">
            {rec}
        </div>
        """, unsafe_allow_html=True)