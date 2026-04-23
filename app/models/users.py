from sqlalchemy import Column, Integer, String, Time, Date
from database.connection import Base

class UserDataModel(Base):
    __tablename__ = "user_data"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)  # Relación con UserModel
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    wake_up = Column(Time, nullable=False)
    sleep_time = Column(Time, nullable=False)
    tasks_days = Column(String, nullable=False)  # luego puedes normalizar


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    
    # --- Gamification Fields ---
    xp = Column(Integer, default=0, nullable=False)
    level = Column(Integer, default=1, nullable=False)
    current_streak = Column(Integer, default=0, nullable=False)
    last_active_date = Column(Date, nullable=True)

