from fastapi import FastAPI
from .database import engine, Base
from . import models

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Santos Soluções - IBRAC Financial System")

from .routes import institutions, credit_lines, collateral, simulator, ocr

app.include_router(institutions.router)
app.include_router(credit_lines.router)
app.include_router(collateral.router)
app.include_router(simulator.router)
app.include_router(ocr.router)

@app.get("/")
def read_root():
    return {"message": "IBRAC Financial System API is running"}
