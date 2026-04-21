from pydantic import BaseModel
from datetime import date

class DailyMetrics(BaseModel):
    date: date
    total_tasks: int
    completed: int
    failed: int
    pending: int
    completion_rate: float
    delta_rate: float  # 🔥 Nuevo

class WeeklyMetrics(BaseModel):
    week_start: date
    week_end: date
    total_tasks: int
    completed: int
    failed: int
    completion_rate: float
    delta_rate: float  # 🔥 Nuevo

class MonthlyMetrics(BaseModel): # 🔥 Nuevo
    month_start: date
    month_end: date
    total_tasks: int
    completed: int
    failed: int
    completion_rate: float
    delta_rate: float