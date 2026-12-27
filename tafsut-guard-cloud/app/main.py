
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.config import APP_NAME, APP_VERSION, API_PREFIX
from app.schemas import SensorData, SensorResponse
from app.storage import (
    init_database,
    save_sensor_data,
    get_latest_sensor_data
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()
    yield


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Cloud API for Tafsut Guard forest monitoring system",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Tafsut Guard Cloud API",
        "version": APP_VERSION,
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "cloud-api"
    }


@app.post(
    f"{API_PREFIX}/sensor-data",
    response_model=SensorResponse,
    status_code=201
)
def receive_sensor_data(data: SensorData):
    record_id, received_at = save_sensor_data(data)

    return {
        **data.model_dump(),
        "id": record_id,
        "received_at": received_at
    }


@app.get(
    f"{API_PREFIX}/sensor-data/latest",
    response_model=SensorResponse
)
def latest_sensor_data():
    data = get_latest_sensor_data()

    if data is None:
        raise HTTPException(
            status_code=404,
            detail="No sensor data available"
        )

    return data
