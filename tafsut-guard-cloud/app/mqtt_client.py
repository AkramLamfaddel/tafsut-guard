
import json
import requests
import paho.mqtt.client as mqtt

from app.config import (
    MQTT_HOST,
    MQTT_PORT,
    MQTT_USERNAME,
    MQTT_PASSWORD,
    MQTT_TOPIC,
    CLOUD_API_URL
)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"[MQTT] Connexion échouée : {reason_code}")
        return

    print("[MQTT] Connecté à Mosquitto")

    client.subscribe(MQTT_TOPIC, qos=1)
    print(f"[MQTT] Abonné au topic : {MQTT_TOPIC}")


def on_message(client, userdata, message):
    try:
        payload = json.loads(message.payload.decode("utf-8"))

        print(f"\n[MQTT] Données reçues : {payload}")

        response = requests.post(
            CLOUD_API_URL,
            json=payload,
            timeout=5
        )

        if response.status_code == 201:
            print("[CLOUD] Données enregistrées avec succès")
            print(f"[CLOUD] Réponse : {response.json()}")
        else:
            print(f"[CLOUD] Erreur HTTP : {response.status_code}")
            print(response.text)

    except json.JSONDecodeError:
        print("[ERROR] Message MQTT JSON invalide")

    except requests.RequestException as error:
        print(f"[ERROR] Connexion FastAPI : {error}")

    except Exception as error:
        print(f"[ERROR] {error}")


def main():
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="tafsut-cloud-client"
    )

    client.username_pw_set(
        MQTT_USERNAME,
        MQTT_PASSWORD
    )

    client.on_connect = on_connect
    client.on_message = on_message

    print("[CLOUD] Démarrage du client MQTT...")

    client.connect(MQTT_HOST, MQTT_PORT, 60)

    client.loop_forever()


if __name__ == "__main__":
    main()
