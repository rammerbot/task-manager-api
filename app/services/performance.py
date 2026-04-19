def get_task_performance(db, user_id):
    from models.scheduled_tasks import ScheduledTaskModel

    tasks = db.query(ScheduledTaskModel)\
        .filter(ScheduledTaskModel.user_id == user_id)\
        .all()

    performance = {}

    for t in tasks:
        if t.task_id not in performance:
            performance[t.task_id] = {"ok": 0, "fail": 0}

        if t.status == "Completada":
            performance[t.task_id]["ok"] += 1
        elif t.status == "No realizada":
            performance[t.task_id]["fail"] += 1

    result = {}

    for task_id, data in performance.items():
        total = data["ok"] + data["fail"]

        if total == 0:
            result[task_id] = 50
        else:
            result[task_id] = (data["ok"] / total) * 100

    return result