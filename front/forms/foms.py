import streamlit as st
import requests
import pandas as pd

from services.get_headers import api_post, api_request, api_get


# Formulario para editar el perfil del usuario
def profile_form():
    with st.form("profile_form"):
        name = st.text_input("Nombre")
        age = st.number_input("Edad", min_value=0, max_value=120)
        dias = st.multiselect("Días", ["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado"])
        wake_up = st.time_input("Hora de despertar")
        sleep_time = st.time_input("Hora de dormir")
        submit = st.form_submit_button("Guardar")

    if submit:
        if not name or len(name) < 2:
            st.error("Nombre inválido")
            return

        payload = {
            "name": name,
            "age": age,
            "tasks_days": dias,
            "wake_up": wake_up.strftime("%H:%M"),
            "sleep_time": sleep_time.strftime("%H:%M")
        }

        res = api_post("user_data_form", payload)

        if res:
            st.success("Guardado correctamente")

# Formulario para editar el perfil de trabajo del usuario
def work_form():
    if "data" not in st.session_state:
        st.session_state.data = []

    with st.form(key="work_form"):
        work_days = st.multiselect("seleccione los dias de trabajo", ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"], key="work_days")
        start_hour = st.time_input("Hora de inicio de trabajo", key="start_hour", value="00:00")
        end_hour = st.time_input("Hora de fin de trabajo", key="end_hour", value="00:00")
        work_type = st.selectbox("Tipo de trabajo", ["Oficina", "Remoto", "Mixto"], key="work_type")
        energy_peak_hours = st.selectbox("Horas pico de energía", ["Mañana", "Tarde", "Noche"], key="energy_peak_hours")
        submit = st.form_submit_button("Guardar Perfil de Trabajo")

    if submit:
        if not work_days:
            st.error("Por favor, seleccione al menos un día de trabajo.")
            return
        elif not start_hour:
            st.error("Por favor, ingrese la hora de inicio de trabajo.")
            return 
        elif not end_hour:
            st.error("Por favor, ingrese la hora de fin de trabajo.")
            return
        else:     
            payload = {
                "work_days": work_days,
                "start_hour": start_hour.strftime("%H:%M"),
                "end_hour": end_hour.strftime("%H:%M"),
                "work_type": work_type,
                "energy_peak_hours": energy_peak_hours
            }
            res = api_post("form_work", payload)
            if res:
                st.success("Guardado correctamente")
            else:
                st.error("Error al guardar los datos del perfil de trabajo.")

# Formulario para agregar tareas fijas del usuario
def tasks_form():

    if "data" not in st.session_state:
        st.session_state.data = []

    with st.form(key="tasks_form"):

        task_name = st.text_input("Nombre de la tarea", key="task_name")
        task_description = st.text_area("Descripción de la tarea", key="task_description")
        flexible = st.checkbox("¿Es una tarea flexible?", key="flexible")
        task_type = st.selectbox("Tipo de tarea", ["Salud", "Hogar", "Estudio", "Trabajo personal", "Ocio"], key="task_type")
        priority = st.selectbox("Prioridad de la tarea", ["Baja", "Media", "Alta"], key="priority")
        frecuency = st.selectbox("Frecuencia de la tarea", ["Diaria", "Interdiaria", "Semanal"], key="frecuency")
        submit = st.form_submit_button("Guardar Tarea")

    if submit:
        if not task_name:
            st.error("Por favor, ingrese el nombre de la tarea.")
            return
        elif not task_description:
            st.error("Por favor, ingrese la descripción de la tarea.")
            return
        else:
          payload = {
            "task_name": task_name,
            "task_description": task_description,
            "flexible": flexible,
            "task_type": task_type,
            "priority": priority,
            "frecuency": frecuency
            }
        res = api_post("form_fixed_tasks", payload)

        if res:
            st.success("Guardado correctamente")

def login_form():
    with st.form(key="login_form"):
        name = st.text_input("Nombre de usuario")
        password = st.text_input("Contraseña", type="password")
        submit = st.form_submit_button("Iniciar Sesión")

    if submit:
        res = requests.post(
            "http://localhost:8000/api/login",
            json={'name': name, 'password': password}
        )

        if res.status_code == 200:
            token = res.json().get("access_token")  # 🔐 FIX

            st.session_state.token = token

            st.success("Inicio de sesión exitoso")

            st.rerun()  # 🔥 IMPORTANTE
        else:
            st.error("Credenciales inválidas")


def generate_schedule():

    st.title("📅 Generar planificación automática")

    if st.button("Generar agenda"):

        with st.spinner("Generando agenda..."):

            res = api_post("generate_schedule", {})

        # 🔴 manejar errores reales
        if not res:
            st.error("Error de conexión con el backend")
            return

        if res.status_code != 200:
            st.error(f"Error {res.status_code}: {res.text}")
            return

        data = res.json()

        st.success(data.get("message", "Agenda generada"))

        tasks = data.get("tasks", [])

        if not tasks:
            st.warning("No se generaron tareas")
            return

        # 🔥 normalizar datos (MUY IMPORTANTE)
        for t in tasks:
            t["start_time"] = str(t["start_time"])
            t["end_time"] = str(t["end_time"])

        df = pd.DataFrame(tasks)

        st.subheader("📊 Agenda generada (preview)")
        st.dataframe(df, use_container_width=True)

def edit_task_form(task_id: int):
    st.title("✏️ Editar tarea")

    # 🔥 obtener tarea desde backend
    res = api_get(f"fixed_tasks/{task_id}")

    if not res:
        st.error("Error de conexión")
        return

    if res.status_code != 200:
        st.error(f"Error {res.status_code}: {res.text}")
        return

    task = res.json()

    with st.form("edit_task_form"):

        name = st.text_input("Nombre", value=task["task_name"])
        description = st.text_area("Descripción", value=task["task_description"])
        flexible = st.checkbox("Flexible", value=bool(task["flexible"]))

        task_type = st.selectbox(
            "Tipo",
            ["Salud", "Hogar", "Estudio", "Trabajo personal", "Ocio"],
            index=["Salud", "Hogar", "Estudio", "Trabajo personal", "Ocio"].index(task["task_type"])
        )

        priority = st.selectbox(
            "Prioridad",
            ["Baja", "Media", "Alta"],
            index=["Baja", "Media", "Alta"].index(task["priority"])
        )

        frecuency = st.selectbox(
            "Frecuencia",
            ["Diaria", "Interdiaria", "Semanal"],
            index=["Diaria", "Interdiaria", "Semanal"].index(task["frecuency"])
        )

        submit = st.form_submit_button("Guardar cambios")

    # 🔥 fuera del form
    if submit:

        payload = {
            "task_name": name,
            "task_description": description,
            "flexible": flexible,
            "task_type": task_type,
            "priority": priority,
            "frecuency": frecuency
        }

        with st.spinner("Actualizando tarea..."):
            res = api_request(
                "PUT",
                f"update_tasks/{task_id}",
                json=payload
            )

        if not res:
            st.error("Error de conexión")
            return

        if res.status_code == 200:
            st.success("Tarea actualizada")

            st.session_state.view = "list"
            st.session_state.edit_task_id = None

            st.rerun()
        else:
            st.error(f"Error {res.status_code}: {res.text}")

    # 🔙 botón volver
    if st.button("⬅ Volver"):
        st.session_state.view = "list"
        st.session_state.edit_task_id = None
        st.rerun()