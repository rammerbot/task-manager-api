from datetime import datetime, timedelta

from models.users import UserDataModel
from models.tasks import TaskModel
from models.work import WorkModel
from database.deps import Session 


def adjust_task_duration(task, performance_score):
    """
    Ajusta la duración de la tarea.
    Si la tarea es flexible y tiene un histórico de fallas (<40%), 
    reducimos el tiempo para disminuir la fricción psicológica.
    """
    base_minutes = 60
    
    if task.flexible:
        if performance_score < 40:
            return timedelta(minutes=30)  # Tarea más corta, más fácil de empezar
        elif performance_score > 80:
            return timedelta(minutes=90)  # Estado de flujo, aprovechar el impulso
            
    return timedelta(minutes=base_minutes)

def is_in_energy_peak(current_time, peak_preference):
    """Evalúa si la hora actual coincide con el pico de energía del usuario"""
    hour = current_time.hour
    if peak_preference == "Mañana" and 6 <= hour < 12: return True
    if peak_preference == "Tarde" and 12 <= hour < 18: return True
    if peak_preference == "Noche" and 18 <= hour <= 23: return True
    return False

def generate_adaptive_schedule(user_data, work_data_list, tasks, performance, start_date, days=7):
    schedule = []
    
    # 1. Configuración de Prioridades
    priority_weight = {"Alta": 3, "Media": 2, "Baja": 1}
    energy_peak = work_data_list[0].energy_peak_hours if work_data_list else "Mañana"
    
    # 2. Orden Inteligente: Prioridad Alta + Peor Rendimiento van primero para asegurar su ejecución
    tasks_sorted = sorted(
        tasks,
        key=lambda t: (
            -priority_weight.get(t.priority, 1), 
            performance.get(t.id, 50) 
        )
    )

    # Diccionario para controlar cuándo fue la última vez que se agendó una tarea
    last_scheduled_date = {}
    break_duration = timedelta(minutes=15) # Buffer de descanso entre tareas

    # 3. Bucle Multi-día
    for day_offset in range(days):
        current_day = start_date + timedelta(days=day_offset)
        
        # Horarios límite del día
        wake = datetime.combine(current_day, user_data.wake_up)
        sleep = datetime.combine(current_day, user_data.sleep_time)
        if sleep <= wake:
            sleep += timedelta(days=1) # Manejar si duerme pasada la medianoche

        # Extraer bloques de trabajo para el día de hoy
        work_blocks = []
        for w in work_data_list:
            ws = datetime.combine(current_day, w.start_hour)
            we = datetime.combine(current_day, w.end_hour)
            if we <= ws:
                we += timedelta(days=1)
            work_blocks.append((ws, we))
        
        work_blocks.sort(key=lambda x: x[0])

        # 4. Calcular "Huecos Libres" exactos cruzando vigilia con trabajo
        free_slots = []
        current_time = wake
        for ws, we in work_blocks:
            if current_time < ws:
                free_slots.append([current_time, ws])
            current_time = max(current_time, we)
        if current_time < sleep:
            free_slots.append([current_time, sleep])

        # 5. Intentar agendar tareas en los huecos libres
        tasks_for_today = tasks_sorted.copy()
        
        for slot in free_slots:
            slot_start = slot[0]
            slot_end = slot[1]
            
            i = 0
            while i < len(tasks_for_today) and slot_start < slot_end:
                task = tasks_for_today[i]
                
                # --- Control de Frecuencia ---
                last_date = last_scheduled_date.get(task.id)
                if last_date:
                    days_since_last = (current_day - last_date).days
                    if task.frecuency == "Interdiaria" and days_since_last < 2:
                        i += 1; continue
                    if task.frecuency == "Semanal" and days_since_last < 7:
                        i += 1; continue
                # -----------------------------

                duration = adjust_task_duration(task, performance.get(task.id, 50))
                
                # --- Alineación de Energía (Heurística) ---
                # Si es de alta prioridad pero NO estamos en el pico de energía,
                # preferiblemente la movemos a otro hueco, pero para evitar que 
                # desaparezca si no hay huecos en el pico, permitiremos que se agende.
                in_peak = is_in_energy_peak(slot_start, energy_peak)
                # if task.priority == "Alta" and task.flexible and not in_peak:
                #     i += 1
                #     continue
                # ------------------------------------------
                
                # Validar si la tarea cabe en el hueco actual
                if slot_start + duration <= slot_end:
                    schedule.append({
                        "task_id": task.id,
                        "date": current_day,
                        "start_time": slot_start.time(),
                        "end_time": (slot_start + duration).time(),
                        "status": "Pendiente"
                    })
                    print(f"[TRACE] Tarea {task.task_name} asignada de {slot_start.time()} a {(slot_start + duration).time()}")
                    
                    # Adelantar el reloj + inyectar descanso cognitivo
                    slot_start += duration + break_duration
                    
                    # Registrar cuándo se agendó y removerla de las pendientes de HOY
                    last_scheduled_date[task.id] = current_day
                    tasks_for_today.pop(i)
                else:
                    print(f"[TRACE] Tarea {task.task_name} ({duration}) NO cabe en el hueco {slot_start.time()} - {slot_end.time()}")
                    # Si no cabe, probar con la siguiente tarea de la lista (más pequeña/baja prioridad)
                    i += 1

    return schedule

def regenerate_schedule_internal(db: Session, user_id: int):
    from models.scheduled_tasks import ScheduledTaskModel
    from services.performance import get_task_performance

    today = datetime.today().date()
    print(f"[DEBUG] Ejecutando regenerate_schedule_internal para user_id={user_id}")

    try:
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

        performance = get_task_performance(db, user_id)

        # 🔥 FIX: evitar locks pesados
        db.query(ScheduledTaskModel)\
            .filter(
                ScheduledTaskModel.user_id == user_id,
                ScheduledTaskModel.date >= today
            ).delete(synchronize_session=False)

        schedule = generate_adaptive_schedule(
            user_data,
            work_data,
            tasks,
            performance,
            start_date=today,
            days=7
        )

        print(f"[DEBUG] Tareas generadas por el algoritmo: {len(schedule)}")

        for item in schedule:
            new_task = ScheduledTaskModel(
                user_id=user_id,
                task_id=item["task_id"],
                date=item["date"],
                start_time=item["start_time"],
                end_time=item["end_time"],
                status="Pendiente",
                is_active=True
            )
            db.add(new_task)

        db.commit()

    except Exception as e:
        db.rollback()
        raise e