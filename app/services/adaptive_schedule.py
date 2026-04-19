from datetime import datetime, timedelta

from models.users import UserDataModel
from models.tasks import TaskModel
from models.work import WorkModel
from database.deps import Session 


def adjust_task_duration(task, performance_score):
    """
    Ajusta duración según rendimiento histórico
    """
    base = 60  # minutos

    if performance_score < 50:
        return timedelta(minutes=30)
    elif performance_score > 80:
        return timedelta(minutes=90)
    
    return timedelta(minutes=60)


def generate_adaptive_schedule(user_data, work_blocks, tasks, performance):
    today = datetime.now().date()

    wake = datetime.combine(today, user_data.wake_up)
    sleep = datetime.combine(today, user_data.sleep_time)

    current = wake
    schedule = []

    # Orden inteligente
    tasks_sorted = sorted(
        tasks,
        key=lambda t: (
            performance.get(t.id, 50),  # peor rendimiento primero
            {"Alta": 3, "Media": 2, "Baja": 1}.get(t.priority, 1)
        )
    )

    for task in tasks_sorted:

        duration = adjust_task_duration(
            task,
            performance.get(task.id, 50)
        )

        while current + duration <= sleep:

            conflict = False

            for wb in work_blocks:
                if not (current + duration <= wb[0] or current >= wb[1]):
                    current = wb[1]
                    conflict = True
                    break

            if conflict:
                continue

            schedule.append({
                "task_id": task.id,
                "start_time": current.time(),
                "end_time": (current + duration).time(),
                "date": today
            })

            current += duration
            break

    return schedule

def regenerate_schedule_internal(db: Session, user_id: int):
    from models.scheduled_tasks import ScheduledTaskModel
    from services.adaptive_schedule import generate_adaptive_schedule
    from services.performance import get_task_performance

    today = datetime.today().date()

    user_data = db.query(UserDataModel)\
        .filter(UserDataModel.user_id == user_id)\
        .first()

    work_data = db.query(WorkModel)\
        .filter(WorkModel.user_id == user_id)\
        .all()

    tasks = db.query(TaskModel)\
        .filter(TaskModel.user_id == user_id)\
        .all()

    if not user_data or not tasks:
        return

    work_blocks = []
    for w in work_data:
        start = datetime.combine(today, w.start_hour)
        end = datetime.combine(today, w.end_hour)
        work_blocks.append((start, end))

    performance = get_task_performance(db, user_id)

    db.query(ScheduledTaskModel)\
        .filter(
            ScheduledTaskModel.user_id == user_id,
            ScheduledTaskModel.date >= today
        ).delete()

    schedule = generate_adaptive_schedule(
        user_data,
        work_blocks,
        tasks,
        performance
    )

    for item in schedule:
        db.add(ScheduledTaskModel(
            user_id=user_id,
            task_id=item["task_id"],
            date=item["date"],
            start_time=item["start_time"],
            end_time=item["end_time"],
            status="Pendiente"
        ))

    db.commit()