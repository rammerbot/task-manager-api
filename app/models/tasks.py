from sqlalchemy import Column, Integer, String, Time
from sqlalchemy.orm import relationship
from database.connection import Base

class TaskModel(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)  # Relación con UserModel
    task_name = Column(String, nullable=False)
    task_description = Column(String, nullable=True)
    flexible = Column(Integer, nullable=False)  # 0 para False, 1 para True
    priority = Column(String, nullable=False)  # Baja, Media, Alta
    task_type = Column(String, nullable=False)  # Salud, Hogar, Estudio, Trabajo personal, Ocio
    frecuency = Column(String, nullable=False)  # Diaria, Interdiaria, Semanal

     # 🔥 relación inversa
    scheduled_tasks = relationship("ScheduledTaskModel", back_populates="task")