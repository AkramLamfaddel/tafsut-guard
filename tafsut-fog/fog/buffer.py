
"""
Tafsut Guard - Persistent Fog Buffer

Stores processed sensor results until the Cloud
confirms successful reception.
"""

import json
import uuid
import threading

from pathlib import Path
from datetime import datetime, timezone


class FogBuffer:

    def __init__(self, file_path="data/fog_buffer.json"):

        self.file_path = Path(file_path)
        self.lock = threading.RLock()

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.file_path.exists():
            self._save([])

    # -----------------------------------------
    # INTERNAL METHODS
    # -----------------------------------------

    def _load(self):

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError("Buffer file must contain a JSON list")

            return data

        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Buffer file is corrupted: {self.file_path}"
            ) from exc

    def _save(self, items):

        temp_path = self.file_path.with_suffix(".tmp")

        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(
                items,
                file,
                indent=4,
                ensure_ascii=False
            )

        temp_path.replace(self.file_path)

    # -----------------------------------------
    # ADD DATA
    # -----------------------------------------

    def add(self, payload):

        if not isinstance(payload, dict):
            raise ValueError("Payload must be a dictionary")

        with self.lock:

            items = self._load()

            record = {
                "id": str(uuid.uuid4()),
                "queued_at": datetime.now(
                    timezone.utc
                ).isoformat(),
                "payload": payload
            }

            items.append(record)
            self._save(items)

            return record["id"]

    # -----------------------------------------
    # READ PENDING DATA
    # -----------------------------------------

    def get_pending(self, limit=50):

        if limit <= 0:
            raise ValueError("Limit must be positive")

        with self.lock:

            items = self._load()

            return items[:limit]

    # -----------------------------------------
    # ACKNOWLEDGE SUCCESSFUL DELIVERY
    # -----------------------------------------

    def acknowledge(self, record_id):

        with self.lock:

            items = self._load()

            remaining = [
                item for item in items
                if item["id"] != record_id
            ]

            if len(remaining) == len(items):
                return False

            self._save(remaining)

            return True

    # -----------------------------------------
    # BUFFER SIZE
    # -----------------------------------------

    def size(self):

        with self.lock:
            return len(self._load())

    # -----------------------------------------
    # CLEAR BUFFER
    # -----------------------------------------

    def clear(self):

        with self.lock:
            self._save([])


# -----------------------------------------
# STANDALONE TEST
# -----------------------------------------

if __name__ == "__main__":

    buffer = FogBuffer("data/test_buffer.json")

    test_data = {
        "station": "edge_01",
        "temp": 42.0,
        "hum": 20.0,
        "gaz": 900,
        "pred_fog": 2,
        "label_fog": "Fire"
    }

    print("\n--- FOG BUFFER TEST ---")

    record_id = buffer.add(test_data)

    print("Data added:", record_id)
    print("Pending records:", buffer.size())

    pending = buffer.get_pending()

    print("Stored payload:", pending[0]["payload"])

    success = buffer.acknowledge(record_id)

    print("Acknowledged:", success)
    print("Remaining records:", buffer.size())

    print("--- TEST COMPLETED ---")
