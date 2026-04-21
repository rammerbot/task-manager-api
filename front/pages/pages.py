from itertools import groupby
from datetime import datetime

import streamlit as st
from requests import Session
import pandas as pd

from services.get_headers import get_headers, api_get, api_put, get_status_style, get_priority_style, api_request
from forms.foms import work_form, profile_form


# Función para mostrar los datos del usuario
def user_data():
    st.title("Datos del usuario")

    res = api_get("user_data")

    if res:
        if res.status_code == 200:
            df = pd.DataFrame(res.json())
            if not df.empty:    
                st.dataframe(df)
                st.button("Editar perfil", on_click=profile_form)
            else:
                profile_form()
        else:
            st.error("Error o no autorizado")
        

# Función para mostrar el perfil de trabajo del usuario
def work_profile():
    headers = get_headers()

    if not headers:
        st.warning("No autenticado")
        return

    res = api_get("work_profile")
    if res.status_code == 200:
        df = pd.DataFrame(res.json())
        if not df.empty:
            st.dataframe(df)
            st.button("Editar perfil de trabajo", on_click=work_form)
        else:
            work_form()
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



def metrics_dashboard():
    st.title("📊 Dashboard de Rendimiento")

    daily = api_get("metrics/daily")
    weekly = api_get("metrics/weekly")
    monthly = api_get("metrics/monthly") # 🔥 Nueva llamada
    history = api_get("metrics/history?days=7")

    # =========================
    # 📅 PESTAÑAS (TABS)
    # =========================
    tab_daily, tab_weekly, tab_monthly = st.tabs(["📅 Hoy", "📊 Semana", "📆 Mes"])

    with tab_daily:
        if daily and daily.status_code == 200:
            data = daily.json()
            
            # Reorganizamos para darle protagonismo al cumplimiento y al delta
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("✅ Completadas", data["completed"])
            col2.metric("❌ Falladas", data["failed"])
            col3.metric("⏳ Pendientes", data["pending"])
            
            # 🔥 Aquí ocurre la magia del Delta
            col4.metric(
                "📈 Cumplimiento", 
                f"{data['completion_rate']}%", 
                f"{data['delta_rate']}% vs Ayer"
            )

            st.progress(min(1.0, max(0.0, data["completion_rate"] / 100.0)))

    with tab_weekly:
        if weekly and weekly.status_code == 200:
            data = weekly.json()
            
            col1, col2, col3 = st.columns(3)
            col1.metric("✅ Completadas", data["completed"])
            col2.metric("❌ Falladas", data["failed"])
            
            col3.metric(
                "📈 Cumplimiento", 
                f"{data['completion_rate']}%", 
                f"{data['delta_rate']}% vs Semana Pasada"
            )

            st.progress(min(1.0, max(0.0, data["completion_rate"] / 100.0)))

    with tab_monthly:
        if monthly and monthly.status_code == 200:
            data = monthly.json()
            
            col1, col2, col3 = st.columns(3)
            col1.metric("✅ Completadas", data["completed"])
            col2.metric("❌ Falladas", data["failed"])
            
            col3.metric(
                "📈 Cumplimiento", 
                f"{data['completion_rate']}%", 
                f"{data['delta_rate']}% vs Mes Pasado"
            )

            st.progress(min(1.0, max(0.0, data["completion_rate"] / 100.0)))

    st.markdown("---")

    # =========================
    # 📈 HISTÓRICO (TENDENCIA)
    # =========================
    st.subheader("📈 Tendencia últimos 7 días")
    
    if history and history.status_code == 200:
        data = history.json()
        if data:
            df = pd.DataFrame.from_dict(data, orient="index")
            df.index = pd.to_datetime(df.index)
            df = df.sort_index()

            st.area_chart(df["rate"])

            with st.expander("Ver detalle en tabla"):
                df_display = df.copy()
                df_display["rate"] = df_display["rate"].astype(str) + "%"
                st.dataframe(df_display, use_container_width=True)
        else:
            st.info("Aún no hay suficientes datos históricos.")


def recommendations_dashboard():
    st.markdown("---")
    st.title("🧠 Insights y Autocorrecciones del Sistema")
    st.caption("El algoritmo analiza tus patrones de éxito y fracaso para optimizar tu agenda de mañana.")

    res = api_get("recommendations")

    if not res:
        st.warning("No se pudo cargar el análisis.")
        return

    data = res.json()
    recs = data.get("recommendations", [])

    if not recs:
        st.info("Sigue completando tareas para generar insights.")
        return

    # Renderizado semántico basado en el tipo de recomendación
    for rec in recs:
        rec_type = rec.get("type", "info")
        icon = rec.get("icon", "💡")
        message = rec.get("message", "")

        # Mapeamos los tipos a los componentes de Streamlit
        if rec_type == "success":
            st.success(f"**{icon}** {message}")
        elif rec_type == "warning":
            st.warning(f"**{icon}** {message}")
        elif rec_type == "error":
            st.error(f"**{icon}** {message}")
        else:
            st.info(f"**{icon}** {message}")