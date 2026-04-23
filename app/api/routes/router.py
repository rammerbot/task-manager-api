from datetime import datetime, timedelta, date
import calendar

from sqlalchemy.orm import joinedload, Session
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from itertools import groupby

from sqlalchemy import func

from schema.forms import UserDataForm, WorkForm, TaskUserForm, UserForm, Login, UpdateTaskStatus
from models.metics import DailyMetrics, WeeklyMetrics, MonthlyMetrics
from database.deps import get_db
from models.users import UserDataModel, UserModel
from models.work import WorkModel
from models.tasks import TaskModel
from database.deps import get_current_user
from services.login import create_access_token, SECRET_KEY, ALGORITHM, verify_password, hash_password
from services.adaptive_schedule import generate_adaptive_schedule, regenerate_schedule_internal
from services.performance import get_task_performance

from services.schedule import generate_schedule_continuous
from models.scheduled_tasks import ScheduledTaskModel
from services.recommendations import generate_recommendations


# 🔥 Función auxiliar para calcular tasas
def calculate_rate(tasks_list):
    total = len(tasks_list)
    if total == 0:
        return 0.0
    completed = sum(1 for t in tasks_list if t.status == "Completada")
    return (completed / total) * 100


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
@router.post("/user_data_form")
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

    try:
        regenerate_schedule_internal(db, current_user.id)
    except Exception as e:
        print(f"Auto-regenerate failed: {e}")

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

                try:
                    regenerate_schedule_internal(db, current_user.id)
                except Exception as e:
                    print(f"Auto-regenerate failed: {e}")

                return {"message": "Trabajo creado"}
            except Exception as e:
                return {"error": f"Failed to create work profile: {e}"}

        work.work_days = ",".join([d.value for d in form.work_days])
        work.start_hour = form.start_hour
        work.end_hour = form.end_hour
        work.work_type = form.work_type
        work.energy_peak_hours = form.energy_peak_hours

        db.commit()

        try:
            regenerate_schedule_internal(db, current_user.id)
        except Exception as e:
            print(f"Auto-regenerate failed: {e}")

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
    # 1. Validación de Duplicados
    existing_task = db.query(TaskModel).filter(
        TaskModel.user_id == current_user.id,
        # Convertimos a minúsculas en SQL para evitar que "Leer" y "leer" pasen como distintas
        func.lower(TaskModel.task_name) == form.task_name.lower() 
    ).first()

    if existing_task:
        raise HTTPException(status_code=400, detail="Ya tienes una tarea registrada con ese nombre.")

    # 2. Validación de Sobrecarga del Algoritmo
    total_tasks = db.query(TaskModel).filter(TaskModel.user_id == current_user.id).count()
    if total_tasks >= 20:
        raise HTTPException(status_code=400, detail="Has alcanzado el límite máximo de 20 tareas fijas. Elimina algunas para mantener tu agenda optimizada.")

    # 3. Creación normal
    task = TaskModel(
    user_id=current_user.id,
    task_name=form.task_name,
    task_description=form.task_description,
    flexible=bool(form.flexible),  # 🔥 FIX
    task_type=form.task_type.value,
    priority=form.priority.value,
    frecuency=form.frecuency.value
    )

    db.add(task)
    db.commit()

    try:
        regenerate_schedule_internal(db, current_user.id)
    except Exception as e:
        print(f"Auto-regenerate failed: {e}")

    return {"message": "Tarea creada exitosamente"}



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

    # Eliminar tareas programadas asociadas para evitar referencias nulas
    db.query(ScheduledTaskModel).filter(ScheduledTaskModel.task_id == task_id).delete(synchronize_session=False)

    db.delete(task)
    db.commit()

    try:
        regenerate_schedule_internal(db, current_user.id)
    except Exception as e:
        print(f"Auto-regenerate failed: {e}")

    return {"message": "Tarea eliminada"}

@router.put("/fixed_tasks/{task_id}")
def edit_task(
    task_id: int,
    form: TaskUserForm,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    task = db.query(TaskModel).filter(
        TaskModel.id == task_id,
        TaskModel.user_id == current_user.id
    ).first()

    if not task:
        raise HTTPException(404, "Tarea no encontrada")

    # Check for duplicate name except for the current task
    existing_task = db.query(TaskModel).filter(
        TaskModel.user_id == current_user.id,
        func.lower(TaskModel.task_name) == form.task_name.lower(),
        TaskModel.id != task_id
    ).first()

    if existing_task:
        raise HTTPException(status_code=400, detail="Ya tienes una tarea registrada con ese nombre.")

    task.task_name = form.task_name
    task.task_description = form.task_description
    task.flexible = bool(form.flexible)
    task.task_type = form.task_type.value
    task.priority = form.priority.value
    task.frecuency = form.frecuency.value

    db.commit()
    
    try:
        regenerate_schedule_internal(db, current_user.id)
    except Exception as e:
        print(f"Auto-regenerate failed: {e}")

    return {"message": "Tarea actualizada exitosamente"}

@router.get("/fixed_tasks/{task_id}")
def get_task_by_id(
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
        raise HTTPException(status_code=404, detail="Tarea no encontrada")

    return task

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
        ScheduledTaskModel.is_active == True,
        ScheduledTaskModel.task_id.isnot(None) # 🔥 Evitar referencias nulas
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
    task = db.query(ScheduledTaskModel).options(joinedload(ScheduledTaskModel.task)).filter(
        ScheduledTaskModel.id == task_id,
        ScheduledTaskModel.user_id == current_user.id
    ).first()

    if not task:
        raise HTTPException(404, "Tarea no encontrada")

    old_status = task.status
    task.status = data.status

    # --- Gamification Logic ---
    if old_status != "Completada" and data.status == "Completada" and task.task:
        user = db.query(UserModel).filter(UserModel.id == current_user.id).first()
        
        # Determine XP
        priority_xp = {"Alta": 50, "Media": 30, "Baja": 10}
        gained_xp = priority_xp.get(task.task.priority, 10)
        
        user.xp += gained_xp
        user.level = (user.xp // 100) + 1

        # Streak Logic
        today = datetime.today().date()
        if user.last_active_date == today:
            pass # Ya sumó la racha hoy
        elif user.last_active_date == today - timedelta(days=1):
            user.current_streak += 1
            user.last_active_date = today
        else:
            user.current_streak = 1
            user.last_active_date = today

    db.commit()
    db.refresh(task)

    return {"message": "Estado actualizado"}

@router.get("/gamification")
def get_gamification(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    user = db.query(UserModel).filter(UserModel.id == current_user.id).first()
    
    return {
        "xp": user.xp,
        "level": user.level,
        "current_streak": user.current_streak,
        "next_level_xp": user.level * 100
    }

# Obtener metricas (Diarias, Semanales y Mensuales)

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
    # Traemos las tareas programadas con su tarea padre unida (JOIN)
    schedule = db.query(ScheduledTaskModel)\
        .options(joinedload(ScheduledTaskModel.task))\
        .filter(
            ScheduledTaskModel.user_id == current_user.id,
            ScheduledTaskModel.task_id.isnot(None) # 🔥 Evitar referencias nulas
        )\
        .all()

    # Traemos el perfil de trabajo para saber su pico de energía
    work_profile = db.query(WorkModel)\
        .filter(WorkModel.user_id == current_user.id)\
        .first()

    recs = generate_recommendations(schedule, work_profile)

    return {
        "total_tasks": len(schedule),
        "recommendations": recs
    }

@router.post("/regenerate_schedule")
def regenerate_schedule(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    user_data = db.query(UserDataModel).filter(UserDataModel.user_id == current_user.id).first()
    tasks = db.query(TaskModel).filter(TaskModel.user_id == current_user.id).all()
    
    if not user_data or not tasks:
        raise HTTPException(400, "Para generar la agenda necesitas tener configurado tu Perfil de Usuario y al menos una Tarea Fija.")
        
    try:
        regenerate_schedule_internal(db, current_user.id)
        return {"message": "Schedule regenerado"}
    except Exception as e:
        print(f"Error regenerando schedule: {e}")
        raise HTTPException(500, "Error regenerando schedule")


@router.get("/metrics/daily", response_model=DailyMetrics)
def get_daily_metrics(
    target_date: date = None,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    if not target_date:
        target_date = date.today()

    # Tareas de hoy
    tasks_today = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date == target_date
    ).all()

    # Tareas de ayer
    yesterday = target_date - timedelta(days=1)
    tasks_yesterday = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date == yesterday
    ).all()

    rate_today = calculate_rate(tasks_today)
    rate_yesterday = calculate_rate(tasks_yesterday)
    
    total = len(tasks_today)
    completed = sum(1 for t in tasks_today if t.status == "Completada")
    failed = sum(1 for t in tasks_today if t.status == "No realizada")
    pending = sum(1 for t in tasks_today if t.status == "Pendiente")

    return {
        "date": target_date,
        "total_tasks": total,
        "completed": completed,
        "failed": failed,
        "pending": pending,
        "completion_rate": round(rate_today, 2),
        "delta_rate": round(rate_today - rate_yesterday, 2) # 🔥 Diferencia
    }

@router.get("/metrics/weekly", response_model=WeeklyMetrics)
def get_weekly_metrics(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    last_week_start = week_start - timedelta(days=7)
    last_week_end = week_start - timedelta(days=1)

    # Consulta semana actual
    tasks_this_week = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date >= week_start,
        ScheduledTaskModel.date <= week_end
    ).all()

    # Consulta semana pasada
    tasks_last_week = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date >= last_week_start,
        ScheduledTaskModel.date <= last_week_end
    ).all()

    rate_this_week = calculate_rate(tasks_this_week)
    rate_last_week = calculate_rate(tasks_last_week)

    total = len(tasks_this_week)
    completed = sum(1 for t in tasks_this_week if t.status == "Completada")
    failed = sum(1 for t in tasks_this_week if t.status == "No realizada")

    return {
        "week_start": week_start,
        "week_end": week_end,
        "total_tasks": total,
        "completed": completed,
        "failed": failed,
        "completion_rate": round(rate_this_week, 2),
        "delta_rate": round(rate_this_week - rate_last_week, 2)
    }

@router.get("/metrics/monthly", response_model=MonthlyMetrics)
def get_monthly_metrics(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    today = date.today()
    
    # Mes actual
    month_start = today.replace(day=1)
    last_day_of_month = calendar.monthrange(today.year, today.month)[1]
    month_end = today.replace(day=last_day_of_month)

    # Mes pasado
    last_month_end = month_start - timedelta(days=1)
    last_month_start = last_month_end.replace(day=1)

    tasks_this_month = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date >= month_start,
        ScheduledTaskModel.date <= month_end
    ).all()

    tasks_last_month = db.query(ScheduledTaskModel).filter(
        ScheduledTaskModel.user_id == current_user.id,
        ScheduledTaskModel.date >= last_month_start,
        ScheduledTaskModel.date <= last_month_end
    ).all()

    rate_this_month = calculate_rate(tasks_this_month)
    rate_last_month = calculate_rate(tasks_last_month)

    total = len(tasks_this_month)
    completed = sum(1 for t in tasks_this_month if t.status == "Completada")
    failed = sum(1 for t in tasks_this_month if t.status == "No realizada")

    return {
        "month_start": month_start,
        "month_end": month_end,
        "total_tasks": total,
        "completed": completed,
        "failed": failed,
        "completion_rate": round(rate_this_month, 2),
        "delta_rate": round(rate_this_month - rate_last_month, 2)
    }