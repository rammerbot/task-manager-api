from fastapi import APIRouter
from schema.forms import TimingForm, WorkForm, TaskUserForm, TaskPriority

from fastapi import Depends
from sqlalchemy.orm import Session
from database.deps import get_db
from models.timing import TimingModel
from models.work import WorkModel

router = APIRouter()

# Prueba de ruta para verificar que la API funciona correctamente
@router.get("/tasks")
def get_tasks():

    return [{"id": 1, "task": "Primer Resultado de la API"}]

# Ruta de prueba para verificar que se reciben los datos del formulario correctamente
@router.post("/test")
def test_test(message: str):
    return {"message": message}

# Ruta para Formulario de tiempos, para verificar que se reciben los datos del formulario correctamente
@router.post("/form_test")
def test_form(form_tasks: TimingForm, db: Session = Depends(get_db)):

    days = ",".join([day.value.capitalize() for day in form_tasks.tasks_days])

    timing = TimingModel(
        wake_up=form_tasks.wake_up,
        sleep_time=form_tasks.sleep_time,
        tasks_days=days,
    )

    db.add(timing)
    db.commit()
    db.refresh(timing)

    return {"message": "Guardado correctamente"}

# Ruta para Formulario de horario de trabajo, para verificar que se reciben los datos del formulario correctamente
@router.post("/form_work"
             , description="Recibe los datos del formulario de horario de trabajo y devuelve un mensaje de confirmación")
def form_work(form_work: WorkForm, db: Session = Depends(get_db)):
    days = ",".join([day.value.capitalize() for day in form_work.work_days])

    work = WorkModel(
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
@router.post("/form_fixed_tasks", description="Recibe los datos del formulario de tareas fijas y devuelve un mensaje de confirmación")
def form_fixed_tasks(form: TaskUserForm):
    return {"message": f"Recibido: {form.task_name}, {form.task_description}, {form.task_days}, {form.task_priority}"}


