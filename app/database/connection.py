from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 🔹 Cambia esto según entorno
DATABASE_URL = "sqlite:///./dev.db"
# Para PostgreSQL después:
# DATABASE_URL = "postgresql://user:password@localhost/db_name"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # solo SQLite
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()