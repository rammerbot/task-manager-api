from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, time
from enum import Enum


# Dias de la semana para el formulario de horarios
class WeekDays(str, Enum):
    Lunes = "Lunes"
    Martes = "Martes"
    Miércoles = "Miércoles"
    Jueves = "Jueves"
    Viernes = "Viernes"
    Sábado = "Sábado"
    Domingo = "Domingo"

class WorkType(str, Enum):
    Oficina = "Oficina"
    Remoto = "Remoto"
    Mixto = "Mixto"

class Frecuency(str, Enum):
    Diaria = "Diaria"
    Interdiaria = "Interdiaria"
    Semanal = "Semanal"

# Prioridad de las tareas para el formulario de tareas fijas
class TaskPriority(str, Enum):
    Baja = "Baja"
    Media = "Media"
    Alta = "Alta"

# Tipo de tarea para el formulario de tareas fijas
class TaskType(str, Enum):
    Salud = "Salud"
    Hogar = "Hogar"
    Estudio = "Estudio"
    Trabajo_personal = "Trabajo personal"
    Ocio = "Ocio"

class EnergyPeakHours(str, Enum):
    Mañana = "Mañana"
    Tarde = "Tarde"
    Noche = "Noche"

# Formulario para recibir los datos de horarios del usuario
class TimingForm(BaseModel):
    wake_up: time = Field(example="07:00")
    sleep_time: time = Field( example="22:00")
    tasks_days: list[WeekDays] = Field(example=["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"])

# Formulario para recibir los datos del horario de trabajo del usuario
class WorkForm(BaseModel):
    work_days: list[WeekDays] = Field(example=["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"])
    start_hour: time = Field(example="17:00")
    end_hour: time = Field(example="23:00")
    work_type: WorkType= Field(example=WorkType.Remoto)
    energy_peak_hours: EnergyPeakHours = Field(example=EnergyPeakHours.Tarde)

class TaskUserForm(BaseModel):
    task_name: str = Field(example="Comprar comida")
    task_description: str = Field(example="Comprar productos necesarios para la semana")
    task_days: list[WeekDays] = Field(example=["Lunes", "Martes", "Miércoles"])
    flexible: bool = Field(example=True)
    task_type: TaskType = Field(example=TaskType.Hogar)
    task_priority: TaskPriority = Field(example=TaskPriority.Media)
    frecuency: Frecuency = Field(example=Frecuency.Semanal)




