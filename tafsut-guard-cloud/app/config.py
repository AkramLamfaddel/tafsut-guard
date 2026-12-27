
APP_NAME = "Tafsut Guard Cloud API"
APP_VERSION = "1.0.0"

API_PREFIX = "/api/v1"

DATABASE_NAME = "tafsut_guard.db"

HOST = "0.0.0.0"
PORT = 8000

# MQTT Configuration
MQTT_HOST = "localhost"
MQTT_PORT = 1883

MQTT_USERNAME = "cloud_api"
MQTT_PASSWORD = "cloud_api"

MQTT_TOPIC = "m2i2a/tafsut_guard/fog/resultats"

# FastAPI endpoint
CLOUD_API_URL = "http://localhost:8000/api/v1/sensor-data"