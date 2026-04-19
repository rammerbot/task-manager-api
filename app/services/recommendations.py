from collections import defaultdict
from datetime import datetime, timedelta


def generate_recommendations(schedule):
    """
    schedule: lista de tareas con status, prioridad, horarios
    """

    recommendations = []

    if not schedule:
        return ["No hay datos suficientes para generar recomendaciones"]

    total = len(schedule)
    completed = sum(1 for t in schedule if t.status == "Completada")
    failed = sum(1 for t in schedule if t.status == "No realizada")

    completion_rate = (completed / total) * 100

    # 🔹 1. Recomendación general por rendimiento
    if completion_rate >= 80:
        recommendations.append("🔥 Excelente consistencia, puedes aumentar carga de tareas progresivamente.")
    elif completion_rate >= 50:
        recommendations.append("⚖️ Buen rendimiento, pero hay margen de mejora en consistencia.")
    else:
        recommendations.append("⚠️ Bajo cumplimiento, reduce carga o mejora planificación.")

    # 🔹 2. Análisis por prioridad
    priority_fail = defaultdict(int)

    for task in schedule:
        if task.status == "No realizada":
            priority_fail[task.task.priority] += 1

    if priority_fail:
        worst_priority = max(priority_fail, key=priority_fail.get)

        if worst_priority == "Alta":
            recommendations.append("🚨 Estás fallando tareas de ALTA prioridad. Reorganiza tu día.")
        elif worst_priority == "Media":
            recommendations.append("⚠️ Las tareas medias no se están completando bien.")
        else:
            recommendations.append("ℹ️ Fallas en tareas de baja prioridad (impacto menor).")

    # 🔹 3. Análisis por horario (energía)
    morning_fail = 0
    night_fail = 0

    for task in schedule:
        hour = int(str(task.start_time).split(":")[0])

        if task.status == "No realizada":
            if hour < 12:
                morning_fail += 1
            else:
                night_fail += 1

    if morning_fail > night_fail:
        recommendations.append("🌅 Tu rendimiento en la mañana es bajo. Considera tareas simples.")
    elif night_fail > morning_fail:
        recommendations.append("🌙 Tu rendimiento cae en la tarde/noche.")

    # 🔹 4. Sobrecarga
    if total > 10:
        recommendations.append("📉 Tienes demasiadas tareas. Reduce carga diaria.")

    # 🔹 5. Consistencia
    last_days = sorted(schedule, key=lambda x: x.date, reverse=True)[:5]
    streak = sum(1 for t in last_days if t.status == "Completada")

    if streak >= 4:
        recommendations.append("📈 Alta consistencia reciente. Mantén el ritmo.")
    elif streak <= 2:
        recommendations.append("📉 Baja consistencia reciente. Ajusta tu rutina.")

    return recommendations