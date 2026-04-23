import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.connection import SessionLocal
from models.users import UserDataModel, UserModel
from models.work import WorkModel
from models.tasks import TaskModel
from models.scheduled_tasks import ScheduledTaskModel

db = SessionLocal()
user = db.query(UserModel).first()
if not user:
    print("No users found")
    sys.exit()

user_id = user.id
print(f"User ID: {user_id}")

user_data = db.query(UserDataModel).filter(UserDataModel.user_id == user_id).first()
work_data = db.query(WorkModel).filter(WorkModel.user_id == user_id).all()
tasks = db.query(TaskModel).filter(TaskModel.user_id == user_id).all()

print(f"User Data: Wake: {user_data.wake_up if user_data else 'None'}, Sleep: {user_data.sleep_time if user_data else 'None'}, Days: {user_data.tasks_days if user_data else 'None'}")
print(f"Work Data: {[(w.start_hour, w.end_hour) for w in work_data]}")
print(f"Tasks: {[(t.task_name, t.frecuency) for t in tasks]}")

if not user_data or not tasks:
    print("Missing data")
    sys.exit()

print("Checking DB for Scheduled Tasks...")
scheduled_tasks = db.query(ScheduledTaskModel).all()
print(f"Total tasks in DB: {len(scheduled_tasks)}")
for t in scheduled_tasks:
    print(f"ID: {t.id}, Task ID: {t.task_id}, Date: {t.date}, Start: {t.start_time}, End: {t.end_time}, Active: {t.is_active}")
