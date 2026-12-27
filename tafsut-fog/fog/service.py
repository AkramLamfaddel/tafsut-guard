
"""
Tafsut Guard - Fog MQTT Service

Responsibilities:
- Receive ESP32 sensor messages.
- Validate and process sensor data.
- Run independent Fog AI inference.
- Store processed results in a persistent buffer.
- Publish results to MQTT with QoS 1.
- Remove buffered records after broker acknowledgment.
"""

import json
import logging
import threading

import paho.mqtt.client as mqtt

from fog.config import (
    MQTT_HOST,
    MQTT_PORT,
    TOPIC_INPUT,
    TOPIC_HEARTBEAT,
    TOPIC_OUTPUT,
    MQTT_USERNAME,
    MQTT_PASSWORD
)

from fog.processor import process_sensor_data
from fog.buffer import FogBuffer


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("fog.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("TafsutFog")


# --------------------------------------------------
# BUFFER AND PENDING PUBLICATIONS
# --------------------------------------------------

buffer = FogBuffer("data/fog_buffer.json")

# Maps MQTT message IDs to persistent buffer record IDs.
inflight = {}

inflight_lock = threading.RLock()


# --------------------------------------------------
# PUBLISH PENDING BUFFER RECORDS
# --------------------------------------------------

def publish_pending(client):

    if not client.is_connected():
        logger.warning("MQTT disconnected. Buffer retained.")
        return

    pending_records = buffer.get_pending(limit=50)

    for record in pending_records:

        record_id = record["id"]

        with inflight_lock:

            # Do not publish the same record twice concurrently.
            if record_id in inflight.values():
                continue

            try:
                payload = json.dumps(
                    record["payload"],
                    ensure_ascii=False
                )

                result = client.publish(
                    TOPIC_OUTPUT,
                    payload,
                    qos=1
                )

                if result.rc == mqtt.MQTT_ERR_SUCCESS:

                    inflight[result.mid] = record_id

                    logger.info(
                        "Publication queued: record=%s, mid=%s",
                        record_id,
                        result.mid
                    )

                else:

                    logger.error(
                        "MQTT publication failed: rc=%s",
                        result.rc
                    )

                    break

            except Exception:
                logger.exception(
                    "Error publishing buffer record %s",
                    record_id
                )
                break


# --------------------------------------------------
# MQTT CONNECTION
# --------------------------------------------------

def on_connect(client, userdata, flags, reason_code, properties):

    if reason_code.is_failure:

        logger.error(
            "MQTT connection failed: %s",
            reason_code
        )
        return

    logger.info("Connected to MQTT broker: %s", MQTT_HOST)

    client.subscribe(TOPIC_INPUT, qos=1)
    client.subscribe(TOPIC_HEARTBEAT, qos=1)

    logger.info("Subscribed to: %s", TOPIC_INPUT)
    logger.info("Subscribed to: %s", TOPIC_HEARTBEAT)

    # Retry records that remained in the buffer.
    logger.info("Checking pending Fog records...")

    publish_pending(client)


# --------------------------------------------------
# MQTT PUBLISH ACKNOWLEDGMENT
# --------------------------------------------------

def on_publish(client, userdata, mid, reason_code, properties):

    with inflight_lock:

        record_id = inflight.pop(mid, None)

    if record_id is None:
        return

    if reason_code.is_failure:

        logger.error(
            "Broker rejected publication: mid=%s, reason=%s",
            mid,
            reason_code
        )
        return

    # Broker acknowledged QoS 1 publication.
    removed = buffer.acknowledge(record_id)

    if removed:

        logger.info(
            "Broker acknowledged record %s. Buffer updated.",
            record_id
        )


# --------------------------------------------------
# MQTT DISCONNECTION
# --------------------------------------------------

def on_disconnect(
    client,
    userdata,
    disconnect_flags,
    reason_code,
    properties
):

    logger.warning(
        "MQTT disconnected: %s. Pending records will be retried.",
        reason_code
    )

    # Unacknowledged records remain in persistent storage.
    with inflight_lock:
        inflight.clear()


# --------------------------------------------------
# MQTT MESSAGE RECEIVED
# --------------------------------------------------

def on_message(client, userdata, message):

    try:

        payload = message.payload.decode("utf-8")
        data = json.loads(payload)

        # Heartbeat message
        if message.topic == TOPIC_HEARTBEAT:

            logger.info("Heartbeat received: %s", data)
            return

        # Sensor data message
        if message.topic != TOPIC_INPUT:
            return

        # 1. Validate and run Fog inference.
        processed_data = process_sensor_data(data)

        # 2. Store the result before attempting publication.
        record_id = buffer.add(processed_data)

        logger.info(
            "Sensor data processed and buffered: %s",
            record_id
        )

        # 3. Try to publish pending records.
        publish_pending(client)

        # 4. Display processed information.
        logger.info(
            "Data received from station: %s",
            processed_data["station"]
        )

        print("\n========== FOG SENSOR DATA ==========")

        print(f"Station       : {processed_data['station']}")
        print(f"Temperature   : {processed_data['temp']} °C")
        print(f"Humidity      : {processed_data['hum']} %")
        print(f"Gas           : {processed_data['gaz']}")
        print(f"Flame         : {processed_data['flamme']}")
        print(f"Edge Alert    : {processed_data['alerte']}")

        print(
            f"Edge Prediction: "
            f"{processed_data.get('pred_edge', 'Not provided')}"
        )

        print(
            f"Fog Prediction : "
            f"{processed_data['pred_fog']} "
            f"({processed_data['label_fog']})"
        )

        print(
            f"Inference Time : "
            f"{processed_data['inf_fog_us']} us"
        )

        print(
            f"Predictions Agree: "
            f"{processed_data.get('predictions_agree', 'Unknown')}"
        )

        print(f"Timestamp      : {processed_data['ts']}")

        print(f"Buffer Size    : {buffer.size()}")

        print("=====================================")

    except json.JSONDecodeError:

        logger.error("Invalid JSON received")

    except UnicodeDecodeError:

        logger.error("Invalid UTF-8 message")

    except ValueError as error:

        logger.warning("Invalid sensor data: %s", error)

    except Exception:

        logger.exception(
            "Unexpected error while processing message"
        )


# --------------------------------------------------
# MAIN SERVICE
# --------------------------------------------------

def main():

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="tafsut-fog-python"
    )

    # MQTT Authentication
    client.username_pw_set(
        MQTT_USERNAME,
        MQTT_PASSWORD
    )

    client.on_connect = on_connect
    client.on_message = on_message
    client.on_publish = on_publish
    client.on_disconnect = on_disconnect

    # Automatic reconnection delay.
    client.reconnect_delay_set(
        min_delay=1,
        max_delay=30
    )

    logger.info("Starting Tafsut Guard Fog service...")

    try:

        print("[FOG] Connecting to MQTT broker...")

        client.connect(
            MQTT_HOST,
            MQTT_PORT,
            keepalive=60
        )

        client.loop_forever()

    except KeyboardInterrupt:

        logger.info("Fog service stopped by user")

    except Exception:

        logger.exception("Fog MQTT service error")

    finally:

        client.disconnect()
        logger.info("Fog service disconnected")


if __name__ == "__main__":
    main()
