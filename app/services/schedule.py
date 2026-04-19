from datetime import datetime, timedelta, time


# def generate_schedule_logig(user_data, work_data, tasks):
#     # Aquí iría la lógica para generar el horario basado en los datos del usuario, su perfil de trabajo y sus tareas fijas.
#     # Esto podría incluir algoritmos de optimización, reglas de prioridad, etc.
#     # Por ahora, simplemente devolveremos un mensaje de ejemplo.

#     wake_up = user_data.wake_up
#     sleep_time = user_data.sleep_time

#     # Obtener la fecha actual y combinarla con la hora de despertar para obtener un datetime completo
#     today = datetime.now().date()

#     # Combinar la fecha actual con la hora de despertar para obtener un datetime completo
#     current_date_time  = datetime.combine(today, wake_up)

#     end_day = datetime.combine(today, sleep_time)

#     schedule = []

#     # Bloques de horas de trabajo
#     work_blocks = []
#     for w in work_data:
#         start = datetime.combine(today, w.start_hour)
#         end = datetime.combine(today, w.end_hour)
#         work_blocks.append((start, end))

#     # Ordenar tareas por prioridad
#     priority_map = {"Alta": 3, "Media": 2, "Baja": 1}
#     tasks_sorted = sorted(tasks, key=lambda t: priority_map.get(t.priority, 1), reverse=True)

#     for task in tasks_sorted:
#         duration = timedelta(hours=1)  # Duración fija de 1 hora para cada tarea, esto podría ser dinámico

#         while current_date_time + duration <= end_day:

#             conflict = False
            
#             for wb in work_blocks:
#                 if not (current_date_time + duration <= wb[0] or current_date_time >= wb[1]):
#                     conflict = True
#                     current_date_time = wb[1]  # Mover el tiempo actual al final del bloque de trabajo
#                     break

#             if conflict:
#                 continue

#             # Asignar tarea al horario
#             schedule.append({
#                 "task_id": task.id,
#                 "start_time": current_date_time.time(),
#                 "end_time": (current_date_time + duration).time()
#             })

#             current_date_time += duration  # Mover el tiempo actual al siguiente bloque de tiempo
#             break  # Salir del bucle para asignar la siguiente tarea

#     return schedule


def generate_schedule_continuous(user_data, work_data, tasks, start_date, days=14):

    schedule = []

    priority_map = {"Alta": 1, "Media": 2, "Baja": 3}
    tasks_sorted = sorted(tasks, key=lambda t: priority_map.get(t.priority, 3))

    for day_offset in range(days):

        current_day = start_date + timedelta(days=day_offset)

        current_time = datetime.combine(current_day, user_data.wake_up)
        end_day = datetime.combine(current_day, user_data.sleep_time)

        # Bloques de trabajo
        work_blocks = []
        if work_data:
            work_start = datetime.combine(current_day, work_data.start_hour)
            work_end = datetime.combine(current_day, work_data.end_hour)
            work_blocks.append((work_start, work_end))

        for task in tasks_sorted:

            duration = timedelta(hours=1)

            while current_time + duration <= end_day:

                conflict = False

                for wb in work_blocks:
                    if not (current_time + duration <= wb[0] or current_time >= wb[1]):
                        conflict = True
                        current_time = wb[1]
                        break

                if conflict:
                    continue

                schedule.append({
                    "task_id": task.id,
                    "date": current_day,
                    "start_time": current_time.time(),
                    "end_time": (current_time + duration).time()
                })

                current_time += duration
                break

    return schedule