from sqlalchemy import Column, Integer, String, Boolean, Index
from sqlalchemy.orm import relationship
from database.connection import Base

class TaskModel(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)

    task_name = Column(String, nullable=False)
    task_description = Column(String, nullable=True)

    flexible = Column(Boolean, nullable=False)  # 🔥 FIX

    priority = Column(String, nullable=False)
    task_type = Column(String, nullable=False)
    frecuency = Column(String, nullable=False)

    scheduled_tasks = relationship("ScheduledTaskModel", back_populates="task")

    __table_args__ = (
        Index("idx_task_user", "user_id"),
    )