from fastapi import FastAPI

from app.database import engine, Base
from app import models
from app.routes import employees


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Employee Management API",
    description="API for managing multiple employees",
    version="1.0.0"
)


app.include_router(employees.router)


@app.get("/")
def home():
    return {
        "message": "Employee Management API is working!"
    }