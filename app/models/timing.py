from sqlalchemy import Column, Integer, String, Time
from database.connection import Base

class TimingModel(Base):
    __tablename__ = "timing"

    id = Column(Integer, primary_key=True, index=True)
    wake_up = Column(Time, nullable=False)
    sleep_time = Column(Time, nullable=False)
    tasks_days = Column(String, nullable=False)  # luego puedes normalizar
