from datetime import datetime, time
import sys
import os

# Add app path to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.adaptive_schedule import generate_adaptive_schedule

class MockUser:
    wake_up = time(7, 0)
    sleep_time = time(22, 0)

class MockWork:
    start_hour = time(9, 0)
    end_hour = time(17, 0)
    energy_peak_hours = "Tarde"

class MockTask:
    def __init__(self, id, priority, flexible, frecuency):
        self.id = id
        self.priority = priority
        self.flexible = flexible
        self.frecuency = frecuency

user = MockUser()
work = [MockWork()]
tasks = [
    MockTask(1, "Alta", 1, "Diaria"),
    MockTask(2, "Media", 0, "Semanal"),
    MockTask(3, "Baja", 1, "Interdiaria"),
]

schedule = generate_adaptive_schedule(
    user_data=user,
    work_data_list=work,
    tasks=tasks,
    performance={},
    start_date=datetime.today().date(),
    days=2
)

print(f"Schedule length: {len(schedule)}")
for s in schedule:
    print(s)
