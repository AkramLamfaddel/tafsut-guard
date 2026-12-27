
"""
Tafsut Guard - Fog Data Processor
Validates sensor data and enriches it with
an independent AI prediction from the Fog layer.
"""

import math
from fog.inference import FogInference


# Load the AI model only once.
_inference = None


def get_inference():
    global _inference

    if _inference is None:
        _inference = FogInference()

    return _inference


def process_sensor_data(data):
    """
    Validate, normalize and enrich sensor data.

    Returns:
        Cleaned data with Fog AI prediction.

    Raises:
        ValueError: If sensor data is invalid.
    """

    if not isinstance(data, dict):
        raise ValueError("Sensor data must be a JSON object")

    required_fields = [
        "station", "temp", "hum",
        "gaz", "flamme", "alerte", "ts"
    ]

    # 1. Check required fields
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing field: {field}")

    # 2. Check station
    if not isinstance(data["station"], str) or not data["station"].strip():
        raise ValueError("Invalid station")

    # 3. Check numeric fields
    numeric_fields = ["temp", "hum", "gaz", "flamme", "alerte", "ts"]

    for field in numeric_fields:
        value = data[field]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field} must be numeric")

        if not math.isfinite(value):
            raise ValueError(f"{field} must be finite")

    # 4. Check sensor ranges
    if not -40 <= data["temp"] <= 80:
        raise ValueError("Temperature out of range")

    if not 0 <= data["hum"] <= 100:
        raise ValueError("Humidity out of range")

    if not 0 <= data["gaz"] <= 4095:
        raise ValueError("Gas value out of range")

    if data["flamme"] not in (0, 1):
        raise ValueError("Flame must be 0 or 1")

    if data["alerte"] not in (0, 1, 2):
        raise ValueError("Alert must be 0, 1 or 2")

    if data["ts"] < 0:
        raise ValueError("Timestamp cannot be negative")

    # 5. Normalize sensor data
    cleaned_data = {
        "station": data["station"].strip(),
        "temp": float(data["temp"]),
        "hum": float(data["hum"]),
        "gaz": int(data["gaz"]),
        "flamme": int(data["flamme"]),
        "alerte": int(data["alerte"]),
        "ts": int(data["ts"])
    }

    # 6. Preserve the independent Edge prediction if available.
    # Supports both the agreed pred_edge field and Racha's pred_classe.
    edge_prediction = data.get(
        "pred_edge",
        data.get("pred_classe")
    )

    if edge_prediction is not None:
        if (
            isinstance(edge_prediction, bool)
            or not isinstance(edge_prediction, int)
            or edge_prediction not in (0, 1, 2)
        ):
            raise ValueError("Invalid Edge prediction")

        cleaned_data["pred_edge"] = edge_prediction

    
    # 7. Run independent Fog AI inference
    inference = get_inference()

    fog_result = inference.predict(
        temperature=cleaned_data["temp"],
        humidity=cleaned_data["hum"],
        smoke=cleaned_data["gaz"]
    )

    # 8. Preserve the independent Fog prediction
    cleaned_data.update(fog_result)

    # 9. Apply flame priority, exactly like Edge
    if cleaned_data["flamme"] == 1:
        cleaned_data["alerte"] = 2
    else:
        cleaned_data["alerte"] = cleaned_data["pred_fog"]

    # 10. Compare Edge and Fog predictions
    if "pred_edge" in cleaned_data:
        cleaned_data["predictions_agree"] = (
            cleaned_data["pred_edge"] == cleaned_data["pred_fog"]
        )

    return cleaned_data

