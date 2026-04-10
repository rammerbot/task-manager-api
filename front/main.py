import streamlit as st
from streamlit_option_menu import option_menu

from forms.foms import profile_form, work_form, tasks_form, login_form
from pages.pages import user_data, work_profile, fixed_tasks


def main():

    st.set_page_config(page_title="Administrador de Tareas", page_icon=":calendar:", layout="wide")
    st.title("Administrador de Tareas :calendar:")
    
    with st.sidebar:

        if "token" not in st.session_state:
            st.session_state.token = None
            options = ["iniciar sesion"]
            icons = ["person"]
        else:
            options = [ "Perfil", "Datos de Trabajo","Tareas Fijas" ,"Editar Perfil", "Perfil de Trabajo", "Tareas fijas"] 
            icons = ["person","key","tools","pencil", "briefcase", "check2-square"]
        
        selected = option_menu(
            menu_title="Menú",
            options=options,
            icons=icons,
            menu_icon="cast",
            default_index=0,
            
        )

    if not st.session_state.token:
        selected == "iniciar sesion"
        login_form()
        return st.warning("Debes iniciar sesión")
        pass
    elif selected == "Perfil":
        user_data()
    elif selected == "Datos de Trabajo":
        work_profile()
    elif selected == "Tareas Fijas":
        fixed_tasks()        
    elif selected == "Editar Perfil":
        profile_form()
    elif selected == "Perfil de Trabajo":
        work_form()
    elif selected == "Tareas fijas":
        tasks_form()

if __name__ == "__main__":
    main()