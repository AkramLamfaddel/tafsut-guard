
import sqlite3
from datetime import datetime, timezone

from app.config import DATABASE_NAME
from app.schemas import SensorData


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def init_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station TEXT NOT NULL,
            temp REAL NOT NULL,
            hum REAL NOT NULL,
            gaz INTEGER NOT NULL,
            flamme INTEGER NOT NULL,
            alerte INTEGER NOT NULL,
            ts INTEGER NOT NULL,
            received_at TEXT NOT NULL,
            pred_edge INTEGER,
            pred_fog INTEGER,
            label_fog TEXT,
            inf_fog_us REAL,
            predictions_agree INTEGER
        )
    """)

    # Migration des bases SQLite déjà existantes
    cursor.execute("PRAGMA table_info(sensor_data)")
    existing_columns = {
        row[1] for row in cursor.fetchall()
    }

    new_columns = {
        "pred_edge": "INTEGER",
        "pred_fog": "INTEGER",
        "label_fog": "TEXT",
        "inf_fog_us": "REAL",
        "predictions_agree": "INTEGER"
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE sensor_data ADD COLUMN {column} {data_type}"
            )

    conn.commit()
    conn.close()


def save_sensor_data(data: SensorData):
    conn = get_connection()
    cursor = conn.cursor()

    received_at = datetime.now(timezone.utc).isoformat()

    cursor.execute("""
        INSERT INTO sensor_data (
            station, temp, hum, gaz, flamme, alerte, ts,
            received_at, pred_edge, pred_fog, label_fog,
            inf_fog_us, predictions_agree
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.station,
        data.temp,
        data.hum,
        data.gaz,
        data.flamme,
        data.alerte,
        data.ts,
        received_at,
        data.pred_edge,
        data.pred_fog,
        data.label_fog,
        data.inf_fog_us,
        (
            int(data.predictions_agree)
            if data.predictions_agree is not None
            else None
        )
    ))

    record_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return record_id, received_at


def get_latest_sensor_data():
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM sensor_data
        ORDER BY id DESC
        LIMIT 1
    """)

    result = cursor.fetchone()
    conn.close()

    return dict(result) if result else None
