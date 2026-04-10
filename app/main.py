from fastapi import FastAPI
from api.routes.router import router
from jwt import jwt

from database.connection import Base, engine

# Crear las tablas en la base de datos
Base.metadata.create_all(bind=engine)

def create_app() -> FastAPI:
    app = FastAPI(
        title="Task Manager API",
        version="1.0.0",
        description="API para organización personal y productividad"
    )

    # Incluir rutas
    app.include_router(router, prefix="/api")

    return app

app = create_app()