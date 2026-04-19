from datetime import datetime, timedelta, date

from sqlalchemy.orm import joinedload
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from itertools import groupby

from sqlalchemy.orm import Session

from schema.forms import UserDataForm, WorkForm, TaskUserForm, UserForm, Login, UpdateTaskStatus
from models.metics import DailyMetrics, WeeklyMetrics
from database.deps import get_db
from models.users import UserDataModel, UserModel
from models.work import WorkModel
from models.tasks import TaskModel
from database.deps import get_current_user
from services.login import create_access_token, SECRET_KEY, ALGORITHM, verify_password, hash_password
from services.adaptive_schedule import regenerate_schedule_internal, generate_adaptive_schedule
from services.performance import get_task_performance

from services.schedule import generate_schedule_continuous
from models.scheduled_tasks import ScheduledTaskModel
from services.recommendations import generate_recommendations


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
@router.post("/user_data")
def create_or_update_user_data(
    form: UserDataForm,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    existing = db.query(UserDataModel)\
        .filter(UserDataModel.user_id == current_user.id)\
        .first()

    days = ",".join([d.value for d in form.tasks_days])

    if existing:
        existing.name = form.name
        existing.age = form.age
        existing.wake_up = form.wake_up
        existing.sleep_time = form.sleep_time
        existing.tasks_days = days
    else:
        new_data = UserDataModel(
            user_id=current_user.id,
            name=form.name,
            age=form.age,
            wake_up=form.wake_up,
            sleep_time=form.sleep_time,
            tasks_days=days
        )
        db.add(new_data)

    db.commit()

    # 🔥 trigger
    regenerate_schedule_internal(db, current_user.id)

    return {"message": "Perfil actualizado"}

# Ruta para Formulario de horario de trabajo, para verificar que se reciben los datos del formulario correctamente
@router.post("/form_work")
def create_or_update_work(
    form: WorkForm,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    try:

        work = db.query(WorkModel)\
            .filter(
                WorkModel.user_id == current_user.id
            ).first()

        if not work:
            try:
                days = ",".join([d.value for d in form.work_days])

                work = WorkModel(
                    user_id=current_user.id,
                    work_days=days,
                    start_hour=form.start_hour,
                    end_hour=form.end_hour,
                    work_type=form.work_type,
                    energy_peak_hours=form.energy_peak_hours
                )

                db.add(work)
                db.commit()

                regenerate_schedule_internal(db, current_user.id)

                return {"message": "Trabajo creado"}
            except Exception as e:
                return {"error": f"Failed to create work profile: {e}"}

        work.work_days = ",".join([d.value for d in form.work_days])
        work.start_hour = form.start_hour
        work.end_hour = form.end_hour
        work.work_type = form.work_type
        work.energy_peak_hours = form.energy_peak_hours

        db.commit()

        regenerate_schedule_internal(db, current_user.id)

        return {"message": "Trabajo actualizado"}
    except Exception as e:
        return {"error": f"Failed to update work profile: {e}"}

# Ruta para Formulario de horario de trabajo, para verificar que se reciben los datos del formulario correctamente
@router.post("/form_fixed_tasks")
def create_task(
    form: TaskUserForm,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    task = TaskModel(
        user_id=current_user.id,
        task_name=form.task_name,
        task_description=form.task_description,
        flexible=int(form.flexible),
        task_type=form.task_type.value,
        priority=form.priority.value,
        frecuency=form.frecuency.value
    )

    db.add(task)
    db.commit()

    regenerate_schedule_internal(db, current_user.id)

    return {"message": "Tarea creada"}

@router.put("/update_tasks/{task_id}")
def update_task(
    task_id: int,
    form: TaskUserForm,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    task = db.query(TaskModel)\
        .filter(
            TaskModel.id == task_id,
            TaskModel.user_id == current_user.id
        ).first()

    if not task:
        raise HTTPException(404, "No encontrada")

    task.task_name = form.task_name
    task.task_description = form.task_description
    task.flexible = int(form.flexible)
    task.task_type = form.task_type.value
    task.priority = form.priority.value
    task.frecuency = form.frecuency.value

    db.commit()

    regenerate_schedule_internal(db, current_user.id)

    return {"message": "Tarea actualizada"}

@router.delete("/delete_tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    task = db.query(TaskModel)\
        .filter(
            TaskModel.id == task_id,
            TaskModel.user_id == current_user.id
        ).first()

    if not task:
        raise HTTPException(404, "No encontrada")

    db.delete(task)
    db.commit()

    regenerate_schedule_internal(db, current_user.id)

    return {"message": "Tarea eliminada"}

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

# @router.post("/generate_scheduley")
# def regenerate_schedule(
#     db: Session = Depends(get_db),
#     current_user: UserModel = Depends(get_current_user)
# ):
#     today = datetime.today().date()

#     user_data = db.query(UserDataModel).filter(
#         UserDataModel.user_id == current_user.id
#     ).first()

#     work_data = db.query(WorkModel).filter(
#         WorkModel.user_id == current_user.id
#     ).first()

#     tasks = db.query(TaskModel).filter(
#         TaskModel.user_id == current_user.id
#     ).all()

#     if not user_data or not tasks:
#         raise HTTPException(400, "Faltan datos")

#     # 🔥 SOLO desactivar futuro
#     db.query(ScheduledTaskModel).filter(
#         ScheduledTaskModel.user_id == current_user.id,
#         ScheduledTaskModel.date >= today
#     ).update({"is_active": False})

#     # 🔥 Encontrar última fecha planificada
#     last_date = db.query(ScheduledTaskModel.date).filter(
#         ScheduledTaskModel.user_id == current_user.id
#     ).order_by(ScheduledTaskModel.date.desc()).first()

#     if last_date:
#         start_date = last_date[0] + timedelta(days=1)
#     else:
#         start_date = today

#     # 🔥 Generar horizonte
#     schedule = generate_schedule_continuous(
#         user_data,
#         work_data,
#         tasks,
#         start_date=start_date,
#         days=14
#     )

#     for item in schedule:
#         new_task = ScheduledTaskModel(
#             user_id=current_user.id,
#             task_id=item["task_id"],
#             date=item["date"],
#             start_time=item["start_time"],
#             end_time=item["end_time"],
#             is_active=True
#         )
#         db.add(new_task)

#     db.commit()

#     return {"message": "Agenda regenerada"}


@router.get("/schedule")
def get_schedule(db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)):
    tasks = db.query(ScheduledTaskModel).options(
        joinedload(ScheduledTaskModel.task)
    ).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.is_active == True
    ).all()

    return [
        {
            "id": t.id,
            "task_id": t.task_id,
            "task_name": t.task.task_name,  # 🔥 clave
            "date": t.date,
            "start_time": t.start_time,
            "end_time": t.end_time,
            "status": t.status
        }
        for t in tasks
    ]

@router.put("/schedule/{task_id}/status")
def update_task_status(
    task_id: int,
    data: UpdateTaskStatus,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    task = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.id == task_id,
        ScheduledTaskModel.user_id == current_user.id
    ).first()

    if not task:
        raise HTTPException(404, "Tarea no encontrada")

    task.status = data.status

    db.commit()
    db.refresh(task)

    return {"message": "Estado actualizado"}

# Obtener metricas (Diarias, Semanales y Mensuales)

@router.get("/metrics/daily", response_model=DailyMetrics)
def get_daily_metrics(
    target_date: date = None,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    if not target_date:
        target_date = date.today()

    tasks = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date == target_date
    ).all()

    total = len(tasks)

    completed = sum(1 for t in tasks if t.status == "Completada")
    failed = sum(1 for t in tasks if t.status == "No realizada")
    pending = sum(1 for t in tasks if t.status == "Pendiente")

    completion_rate = (completed / total * 100) if total > 0 else 0

    return {
        "date": str(target_date),
        "total_tasks": total,
        "completed": completed,
        "failed": failed,
        "pending": pending,
        "completion_rate": round(completion_rate, 2)
    }

@router.get("/metrics/weekly", response_model=WeeklyMetrics)
def get_weekly_metrics(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    today = date.today()

    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    tasks = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date >= week_start,
        ScheduledTaskModel.date <= week_end
    ).all()

    total = len(tasks)
    completed = sum(1 for t in tasks if t.status == "Completada")
    failed = sum(1 for t in tasks if t.status == "No realizada")

    completion_rate = (completed / total * 100) if total > 0 else 0

    return {
        "week_start": str(week_start),
        "week_end": str(week_end),
        "total_tasks": total,
        "completed": completed,
        "failed": failed,
        "completion_rate": round(completion_rate, 2)
    }

@router.get("/metrics/history")
def get_metrics_history(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    today = date.today()
    start_date = today - timedelta(days=days)

    tasks = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date >= start_date
    ).all()

    result = {}

    for t in tasks:
        d = str(t.date)

        if d not in result:
            result[d] = {"completed": 0, "failed": 0, "total": 0}

        result[d]["total"] += 1

        if t.status == "Completada":
            result[d]["completed"] += 1
        elif t.status == "No realizada":
            result[d]["failed"] += 1

    # calcular %
    for d in result:
        total = result[d]["total"]
        result[d]["rate"] = round(result[d]["completed"] / total * 100, 2) if total else 0

    return result

# Recomendaciones del sistema inteligente
@router.get("/recommendations")
def get_recommendations(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    schedule = db.query(ScheduledTaskModel)\
        .filter(ScheduledTaskModel.user_id == current_user.id)\
        .all()

    if not schedule:
        return {"recommendations": ["No hay datos aún"]}

    recs = generate_recommendations(schedule)

    return {
        "total_tasks": len(schedule),
        "recommendations": recs
    }

# Nuevo generate schedule
@router.post("/regenerate_schedule")
def regenerate_schedule(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    today = datetime.today().date()

    user_data = db.query(UserDataModel)\
        .filter(UserDataModel.user_id == current_user.id)\
        .first()

    work_data = db.query(WorkModel)\
        .filter(WorkModel.user_id == current_user.id)\
        .all()

    tasks = db.query(TaskModel)\
        .filter(TaskModel.user_id == current_user.id)\
        .all()

    if not user_data or not tasks:
        raise HTTPException(400, "Datos incompletos")

    # 🔹 bloques de trabajo
    work_blocks = []
    for w in work_data:
        start = datetime.combine(today, w.start_hour)
        end = datetime.combine(today, w.end_hour)
        work_blocks.append((start, end))

    # 🔹 rendimiento histórico
    performance = get_task_performance(db, current_user.id)

    # 🔹 limpiar SOLO futuro
    db.query(ScheduledTaskModel)\
        .filter(
            ScheduledTaskModel.user_id == current_user.id,
            ScheduledTaskModel.date >= today
        ).delete()

    # 🔹 generar nuevo schedule
    schedule = generate_adaptive_schedule(
        user_data,
        work_blocks,
        tasks,
        performance
    )

    # 🔹 guardar
    for item in schedule:
        new_task = ScheduledTaskModel(
            user_id=current_user.id,
            task_id=item["task_id"],
            date=item["date"],
            start_time=item["start_time"],
            end_time=item["end_time"],
            status="Pendiente"
        )
        db.add(new_task)

    db.commit()

    return {"message": "Schedule regenerado inteligentemente"}