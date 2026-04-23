from datetime import datetime
from sqlalchemy import Column, Integer, String, Time, Date, DateTime, Boolean, ForeignKey, Index
from database.connection import Base
from sqlalchemy.orm import relationship

class ScheduledTaskModel(Base):
    __tablename__ = "scheduled_tasks"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, nullable=False, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), index=True)

    date = Column(Date, index=True)
    start_time = Column(Time)
    end_time = Column(Time)

    status = Column(String, default="Pendiente", index=True)

    is_active = Column(Boolean, default=True)
    generated_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("TaskModel", back_populates="scheduled_tasks")

    __table_args__ = (
        Index("idx_user_date", "user_id", "date"),
    )