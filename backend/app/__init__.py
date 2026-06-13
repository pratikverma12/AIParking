import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routers import locations, predict

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Parking Detection API",
    description="API for parking space detection and availability prediction",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(locations.router, prefix="/api", tags=["locations"])
app.include_router(predict.router, prefix="/api", tags=["predict"])


@app.get("/")
async def root():
    return {"message": "Smart Parking Detection API", "docs": "/docs"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}