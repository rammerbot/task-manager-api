import streamlit as st
from streamlit_option_menu import option_menu

# Forms
from forms.foms import (
    profile_form,
    work_form,
    tasks_form,
    login_form,
    generate_schedule,
    edit_task_form
)

# Pages
from pages.pages import (
    user_data,
    work_profile,
    fixed_tasks,
    get_schedule,
    metrics_dashboard,
    recommendations_dashboard
)


def init_session():
    """Inicializa variables de sesión"""
    if "token" not in st.session_state:
        st.session_state.token = None

    # Control de vistas internas (muy importante)
    if "view" not in st.session_state:
        st.session_state.view = "list"

    if "edit_task_id" not in st.session_state:
        st.session_state.edit_task_id = None


def sidebar_menu():
    """Menú lateral estable"""
    with st.sidebar:
        if not st.session_state.token:
            selected = option_menu(
                menu_title="Menú",
                options=[
                    "Login",
                ],
                icons=[
                    "person",
                ],
                menu_icon="cast",
                default_index=0,
            )
        else:
            selected = option_menu(
                menu_title="Menú",
                options=[
                    "Perfil",
                    "Datos de Trabajo",
                    "Tareas Fijas",
                    "Agregar Tarea",
                    "Agenda",
                    "Rendimiento"
                ],
                icons=[
                    "person",
                    "briefcase",
                    "check-square",
                    "plus-square",
                    "calendar3",
                    "bar-chart"
                ],
                menu_icon="cast",
                default_index=0,
            )

    return selected


def handle_auth(selected):
    """Control de autenticación"""
    if not st.session_state.token:
        if selected == "Login":
            login_form()
        else:
            st.warning("Debes iniciar sesión")
        return False
    return True


def router(selected):
    """Router principal"""

    # ======================
    # PERFIL
    # ======================
    if selected == "Perfil":
        user_data()

    elif selected == "Datos de Trabajo":
        work_profile()

    # ======================
    # TAREAS (con sub-vistas)
    # ======================
    elif selected == "Tareas Fijas":

        if st.session_state.view == "list":
            fixed_tasks()

        elif st.session_state.view == "edit":
            edit_task_form(st.session_state.edit_task_id)

    elif selected == "Agregar Tarea":
        tasks_form()

    # ======================
    # AGENDA
    # ======================
    elif selected == "Agenda":
        get_schedule()

        if st.button("🔄 Regenerar Agenda"):
            generate_schedule()
            st.success("Agenda actualizada")

    # ======================
    # RENDIMIENTO
    # ======================
    elif selected == "Rendimiento":
        metrics_dashboard()
        recommendations_dashboard()


def main():
    st.set_page_config(
        page_title="Administrador de Tareas",
        page_icon="📅",
        layout="wide"
    )

    st.title("Administrador de Tareas 📅")

    # Inicializar estado
    init_session()

    # Sidebar
    selected = sidebar_menu()

    # Autenticación
    if not handle_auth(selected):
        return

    # Router principal
    router(selected)


if __name__ == "__main__":
    main()