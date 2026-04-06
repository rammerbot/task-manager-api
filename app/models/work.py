from sqlalchemy import Column, Integer, String, Time
from database.connection import Base


class WorkModel(Base):

    __tablename__ = "work"

    id = Column(Integer, primary_key=True, index=True)
    work_days = Column(String, nullable=False)  # luego puedes normalizar
    start_hour = Column(Time, nullable=False)
    end_hour = Column(Time, nullable=False)
    work_type = Column(String, nullable=False)
    energy_peak_hours = Column(String, nullable=False)