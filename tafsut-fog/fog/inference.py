
"""
Tafsut Guard - Fog AI Inference
Loads Amira's trained Decision Tree and performs
independent predictions on sensor data received from MQTT.
"""

import os
import time
import logging
from pathlib import Path

import joblib
import pandas as pd
import numpy as np


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

logger = logging.getLogger(__name__)

CLASS_LABELS = {
    0: "Normal",
    1: "High Risk",
    2: "Fire"
}

FEATURES = [
    "temperature_c",
    "humidity_pct",
    "smoke_ppm"
]

# Training ranges observed in jalon2.ipynb.
# These are warnings, not strict physical safety limits.
TRAINING_RANGES = {
    "temperature_c": (9.81, 50.32),
    "humidity_pct": (13.93, 95.94),
    "smoke_ppm": (0.0, 1009.43)
}

PROJECT_DIR = Path(__file__).resolve().parent.parent

DEFAULT_MODEL_PATH = (
    PROJECT_DIR / "models" / "decision_tree.pkl"
)

MODEL_PATH = Path(
    os.getenv("FOG_MODEL_PATH", str(DEFAULT_MODEL_PATH))
)


# --------------------------------------------------
# MODEL LOADING
# --------------------------------------------------

class FogInference:

    def __init__(self, model_path=MODEL_PATH):

        self.model_path = Path(model_path)
        self.model = None

        self.load_model()

    def load_model(self):

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"AI model not found: {self.model_path}"
            )

        self.model = joblib.load(self.model_path)

        # Check that the loaded model has the expected inputs.
        model_features = getattr(
            self.model, "feature_names_in_", None
        )

        if model_features is not None:
            if list(model_features) != FEATURES:
                raise ValueError(
                    f"Unexpected model features: {list(model_features)}"
                )

        logger.info(
            "Decision Tree loaded successfully: %s",
            self.model_path
        )

    # --------------------------------------------------
    # INPUT VALIDATION
    # --------------------------------------------------

    def validate_input(self, temperature, humidity, smoke):

        values = {
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "smoke_ppm": smoke
        }

        for name, value in values.items():

            try:
                number = float(value)
            except (TypeError, ValueError):
                raise ValueError(
                    f"{name} must be numeric"
                )

            if not np.isfinite(number):
                raise ValueError(
                    f"{name} must be a finite number"
                )

            low, high = TRAINING_RANGES[name]

            if not low <= number <= high:
                logger.warning(
                    "%s=%.2f is outside the training range [%.2f, %.2f]",
                    name, number, low, high
                )

            values[name] = number

        if not 0 <= values["humidity_pct"] <= 100:
            raise ValueError("Humidity must be between 0 and 100")

        if values["temperature_c"] < 0:
            raise ValueError("Temperature cannot be negative")

        if values["smoke_ppm"] < 0:
            raise ValueError("Smoke concentration cannot be negative")

        return values

    # --------------------------------------------------
    # PREDICTION
    # --------------------------------------------------

    def predict(self, temperature, humidity, smoke):

        if self.model is None:
            raise RuntimeError("AI model is not loaded")

        values = self.validate_input(
            temperature,
            humidity,
            smoke
        )

        # Preserve the exact training feature order.
        input_data = pd.DataFrame(
            [[
                values["temperature_c"],
                values["humidity_pct"],
                values["smoke_ppm"]
            ]],
            columns=FEATURES
        )

        # Measure inference time.
        start_time = time.perf_counter_ns()

        prediction = int(self.model.predict(input_data)[0])

        elapsed_us = (
            time.perf_counter_ns() - start_time
        ) / 1000.0

        if prediction not in CLASS_LABELS:
            raise ValueError(
                f"Unknown prediction class: {prediction}"
            )

        result = {
            "pred_fog": prediction,
            "label_fog": CLASS_LABELS[prediction],
            "inf_fog_us": round(elapsed_us, 2)
        }

        logger.info(
            "Fog prediction: %s (class %d), %.2f us",
            result["label_fog"],
            prediction,
            elapsed_us
        )

        return result


# --------------------------------------------------
# SIMPLE STANDALONE TEST
# --------------------------------------------------

if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s"
    )

    inference = FogInference()

    test_samples = [
        (22, 65, 80),
        (36, 30, 480),
        (42, 20, 900)
    ]

    for temp, hum, smoke in test_samples:

        result = inference.predict(
            temp,
            hum,
            smoke
        )

        print({
            "temperature": temp,
            "humidity": hum,
            "smoke": smoke,
            **result
        })
