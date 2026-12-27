import json
import paho.mqtt.client as mqtt

# Broker public de la simulation Wokwi (Sana)
SOURCE_BROKER = "broker.emqx.io"
SOURCE_PORT = 1883
SOURCE_TOPICS = [
    ("m2i2a/tafsut_guard/edge/capteurs", 0),
    ("m2i2a/tafsut_guard/edge/heartbeat", 0),
]

# Broker local sécurisé (Racha)
LOCAL_BROKER = "localhost"
LOCAL_PORT = 1883
LOCAL_USER = "edge_esp32"
LOCAL_PASS = "edge_esp32"

# Client publication vers le broker local
local_client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="bridge_tafutguard_local_pub",
)
local_client.username_pw_set(LOCAL_USER, LOCAL_PASS)


def on_local_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print(f"[LOCAL] Connecté à {LOCAL_BROKER}:{LOCAL_PORT} en tant que '{LOCAL_USER}'")
    else:
        print(f"[LOCAL] Échec connexion (rc={reason_code})")


def on_source_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        for topic, qos in SOURCE_TOPICS:
            client.subscribe(topic, qos=qos)
            print(f"[SOURCE] Connecté à {SOURCE_BROKER}:{SOURCE_PORT} -> écoute '{topic}'")
    else:
        print(f"[SOURCE] Échec connexion (rc={reason_code})")


def on_source_message(client, userdata, msg):
    payload_str = msg.payload.decode("utf-8", errors="replace")
    print(f"[REÇU EMQX] {msg.topic} -> {payload_str}")

    try:
        json.loads(payload_str)
    except json.JSONDecodeError:
        print("[AVERTISSEMENT] Payload non JSON, republication telle quelle.")

    info = local_client.publish(msg.topic, payload=msg.payload, qos=msg.qos, retain=False)
    if info.rc == mqtt.MQTT_ERR_SUCCESS:
        print(f"[PUBLIÉ LOCAL] -> {LOCAL_BROKER}:{LOCAL_PORT} ({msg.topic}) sous '{LOCAL_USER}'")
    else:
        print(f"[ERREUR PUBLISH LOCAL] rc={info.rc} sur {msg.topic}")


local_client.on_connect = on_local_connect
local_client.connect(LOCAL_BROKER, LOCAL_PORT, keepalive=60)
local_client.loop_start()

source_client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="bridge_tafutguard_emqx_sub",
)
source_client.on_connect = on_source_connect
source_client.on_message = on_source_message
source_client.connect(SOURCE_BROKER, SOURCE_PORT, keepalive=60)

try:
    source_client.loop_forever()
except KeyboardInterrupt:
    print("\nArrêt du pont demandé par l'utilisateur.")
finally:
    source_client.disconnect()
    local_client.loop_stop()
    local_client.disconnect()