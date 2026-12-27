
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class SensorData(BaseModel):
    station: str = Field(..., min_length=1)

    temp: float
    hum: float
    gaz: int = Field(..., ge=0, le=4095)

    flamme: int = Field(..., ge=0, le=1)
    alerte: int = Field(..., ge=0, le=2)

    ts: int = Field(..., ge=0)

    # Predictions Edge et Fog
    pred_edge: Optional[int] = Field(default=None, ge=0, le=2)
    pred_fog: Optional[int] = Field(default=None, ge=0, le=2)
    label_fog: Optional[str] = None
    inf_fog_us: Optional[float] = Field(default=None, ge=0)
    predictions_agree: Optional[bool] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "station": "edge_01",
                "temp": 42.0,
                "hum": 20.0,
                "gaz": 900,
                "flamme": 1,
                "alerte": 2,
                "ts": 1703,
                "pred_edge": 2,
                "pred_fog": 2,
                "label_fog": "Fire",
                "inf_fog_us": 2105.4,
                "predictions_agree": True
            }
        }
    )


class SensorResponse(SensorData):
    id: int
    received_at: str
