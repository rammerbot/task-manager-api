from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.router import router
from jwt import jwt

from database.connection import Base, engine
from sqlalchemy import text

def auto_migrate():
    with engine.begin() as conn:
        res = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='users' AND column_name='xp';"))
        if not res.fetchone():
            conn.execute(text("ALTER TABLE users ADD COLUMN xp INTEGER NOT NULL DEFAULT 0;"))
            conn.execute(text("ALTER TABLE users ADD COLUMN level INTEGER NOT NULL DEFAULT 1;"))
            conn.execute(text("ALTER TABLE users ADD COLUMN current_streak INTEGER NOT NULL DEFAULT 0;"))
            conn.execute(text("ALTER TABLE users ADD COLUMN last_active_date DATE;"))

# Migrar y luego crear tablas
auto_migrate()
Base.metadata.create_all(bind=engine)

def create_app() -> FastAPI:
    
    app = FastAPI(
        title="Task Manager API",
        version="1.0.0",
        description="API para organización personal y productividad"
    )

    origins = [
    "http://localhost:5173",   # React dev
    "http://127.0.0.1:5173",
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,        # or ["*"] en desarrollo
        allow_credentials=True,
        allow_methods=["*"],          # GET, POST, PUT, DELETE...
        allow_headers=["*"],          # Authorization, Content-Type...
    )
    # Incluir rutas
    app.include_router(router, prefix="/api")

    return app

app = create_app()