from fastapi import APIRouter, HTTPException, Depends
from schema.forms import UserDataForm, WorkForm, TaskUserForm, UserForm
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError

from sqlalchemy.orm import Session

from database.deps import get_db
from models.users import UserDataModel, UserModel
from models.work import WorkModel
from schema.forms import Login
from models.tasks import TaskModel
from database.deps import get_current_user
from services.login import create_access_token, SECRET_KEY, ALGORITHM, verify_password, hash_password


router = APIRouter()

# Ruta para obtener los datos del usuario
@router.get("/user_data", description="devuelve los datos del usuario")
def user_data(db: Session = Depends(get_db),current_user: UserModel = Depends(get_current_user)):
    try:    
        current_user_data = db.query(UserDataModel).filter(UserDataModel.user_id == current_user.id).all()
        return current_user_data
    except Exception as e:
        print(f"Error occurred while fetching user data: {e}")
        return {"error": "Failed to fetch user data"}
    
# Ruta de prueba para verificar que se reciben los datos del formulario correctamente
@router.get("/work_profile", description="devuelve los datos de horario de trabajo cargados por el usuario")
def work_profile(db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    try:
        work_profile = db.query(WorkModel).filter(WorkModel.user_id == current_user.id).all()
        return work_profile

    except Exception as e:
        print(f"Error occurred while fetching work profile: {e}")
        return {"error": "Failed to fetch work profile"}

    
# Ruta para el formulario de tareas fijas, para verificar que se reciben los datos del formulario correctamente
@router.get("/fixed_tasks", description="devuelve los datos de las tareas fijas cargados por el usuario")
def fixed_tasks(db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    try:
        fixed_tasks = db.query(TaskModel).filter(TaskModel.user_id == current_user.id).all()
        return fixed_tasks

    except Exception as e:
        print(f"Error occurred while fetching fixed tasks: {e}")
        return {"error": "Failed to fetch fixed tasks"}

# Ruta para Formulario de tiempos, para verificar que se reciben los datos del formulario correctamente
@router.post("/user_data_form", description="Recibe los datos del formulario de tiempos y devuelve un mensaje de confirmación")
def user_data_form(user_data_form: UserDataForm, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):

    days = ",".join([day.value.capitalize() for day in user_data_form.tasks_days])

    user_data = UserDataModel(
        user_id=current_user.id,
        name=user_data_form.name,
        age=user_data_form.age,
        wake_up=user_data_form.wake_up,
        sleep_time=user_data_form.sleep_time,
        tasks_days=days,
    )

    db.add(user_data)
    db.commit()
    db.refresh(user_data)

    return {"message": "Guardado correctamente"}

# Ruta para Formulario de horario de trabajo, para verificar que se reciben los datos del formulario correctamente
@router.post("/form_work"
             , description="Recibe los datos del formulario de horario de trabajo y " \
             "devuelve un mensaje de confirmación")
def form_work(form_work: WorkForm, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    days = ",".join([day.value.capitalize() for day in form_work.work_days])

    work = WorkModel(
        user_id=current_user.id,
        work_days=days,
        start_hour=form_work.start_hour,
        end_hour=form_work.end_hour,
        work_type=form_work.work_type,
        energy_peak_hours=form_work.energy_peak_hours
    )

    db.add(work)
    db.commit()
    db.refresh(work)
    return {"message": f"Recibido: {work.work_days}, {work.start_hour}, {work.end_hour}, {work.work_type}, {work.energy_peak_hours}"}

# Ruta para Formulario de horario de trabajo, para verificar que se reciben los datos del formulario correctamente
from models.tasks import TaskModel  # ✔ asegúrate

@router.post("/form_fixed_tasks")
def form_fixed_tasks(form: TaskUserForm, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):

    task = TaskModel( 
        user_id=current_user.id,
        task_name=form.task_name,
        task_description=form.task_description,
        flexible = form.flexible,
        task_type=form.task_type.value,
        priority=form.priority.value,
        frecuency=form.frecuency.value
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return {"message": "Guardado correctamente"}
@router.post("/create_user", description="Crea un nuevo usuario con nombre y contraseña")
def create_user(user: UserForm, db: Session = Depends(get_db)):

    hashed_password = hash_password(user.password)
    new_user = UserModel(name=user.name, password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Usuario creado correctamente"}

fake_user = {
    "username": "admin",
    "password": hash_password("1234")
}



oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


@router.post("/login")
def login(data: Login, db: Session = Depends(get_db)):

    user = db.query(UserModel).filter(UserModel.name == data.name).first()

    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    token = create_access_token({"sub": user.name})

    return {
        "access_token": token,
        "token_type": "bearer"
    }

@router.get("/me")
def get_me(current_user: UserModel = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.name
    }