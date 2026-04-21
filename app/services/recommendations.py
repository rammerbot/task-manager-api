from collections import defaultdict
from datetime import date

def get_time_of_day(start_time):
    """Clasifica una hora en mañana, tarde o noche."""
    hour = start_time.hour
    if 6 <= hour < 12: return "Mañana"
    if 12 <= hour < 18: return "Tarde"
    return "Noche"

def generate_recommendations(schedule, work_profile):
    """
    Genera recomendaciones heurísticas basadas en el historial del usuario.
    schedule: Lista de ScheduledTaskModel con la relación .task cargada.
    work_profile: Instancia de WorkModel del usuario.
    """
    recs = []

    if not schedule:
        return [{"type": "info", "icon": "ℹ️", "message": "Aún no hay suficientes datos para analizar tu rendimiento."}]

    total = len(schedule)
    completed_tasks = [t for t in schedule if t.status == "Completada"]
    failed_tasks = [t for t in schedule if t.status == "No realizada"]

    completed = len(completed_tasks)
    failed = len(failed_tasks)
    completion_rate = (completed / total) * 100 if total > 0 else 0

    energy_peak = work_profile.energy_peak_hours if work_profile else "Mañana"

    # 🔹 1. Análisis de Carga General y Consistencia
    if completion_rate >= 80:
        recs.append({
            "type": "success", "icon": "🔥", 
            "message": "Excelente disciplina. Estás completando casi todo tu esquema. El sistema mantendrá las duraciones óptimas de tus tareas."
        })
    elif completion_rate < 50:
        recs.append({
            "type": "error", "icon": "⚠️", 
            "message": "Tu nivel de cumplimiento está por debajo del 50%. Es probable que estés sobreestimando tu tiempo libre. Te sugiero eliminar 1 o 2 tareas fijas de baja prioridad."
        })

    # 🔹 2. Análisis de Energía y Franjas Horarias
    if failed_tasks:
        failed_by_period = defaultdict(int)
        for t in failed_tasks:
            period = get_time_of_day(t.start_time)
            failed_by_period[period] += 1
        
        worst_period = max(failed_by_period, key=failed_by_period.get)
        
        if worst_period == energy_peak:
            recs.append({
                "type": "warning", "icon": "⚡", 
                "message": f"Estás fallando muchas tareas en la **{worst_period}**, que es tu pico de energía declarado. Considera revisar si este sigue siendo tu mejor momento del día en tu perfil de trabajo."
            })
        else:
            recs.append({
                "type": "info", "icon": "🔋", 
                "message": f"Detecté un bajón de rendimiento en la **{worst_period}**. El sistema intentará programar tus tareas flexibles de alta prioridad en tus horas de mayor energía ({energy_peak})."
            })

    # 🔹 3. Análisis de Prioridades Críticas
    failed_high_priority = [t for t in failed_tasks if t.task.priority == "Alta"]
    if failed_high_priority:
        failed_count = len(failed_high_priority)
        recs.append({
            "type": "error", "icon": "🚨", 
            "message": f"Has fallado **{failed_count} tareas de Alta Prioridad**. El sistema les dará precedencia absoluta mañana y las colocará inmediatamente después de tu hora de despertar o inicio de turno."
        })

    # 🔹 4. Análisis de Tareas Flexibles (Fricción Psicológica)
    failed_flexible = [t for t in failed_tasks if t.task.flexible]
    if len(failed_flexible) >= 3:
        recs.append({
            "type": "success", "icon": "🧠", 
            "message": "Noté que postergas tareas flexibles. El algoritmo ha **reducido automáticamente la duración de estas tareas a 30 minutos** en tus próximas agendas para disminuir la fricción y ayudarte a empezar."
        })

    # 🔹 5. Análisis de Categorías (¿Qué área de la vida se está descuidando?)
    if failed_tasks:
        failed_by_type = defaultdict(int)
        for t in failed_tasks:
            failed_by_type[t.task.task_type] += 1
        
        most_failed_type = max(failed_by_type, key=failed_by_type.get)
        if failed_by_type[most_failed_type] >= 2:
            recs.append({
                "type": "warning", "icon": "⚖️", 
                "message": f"Estás descuidando el área de **{most_failed_type}**. Intenta no agendar otras actividades hasta que logres estabilizar esta categoría."
            })

    return recs