from pydantic import BaseModel

class DailyMetrics(BaseModel):
    date: str
    total_tasks: int
    completed: int
    failed: int
    pending: int
    completion_rate: float


class WeeklyMetrics(BaseModel):
    week_start: str
    week_end: str
    total_tasks: int
    completed: int
    failed: int
    completion_rate: float
    