
import paho.mqtt.client as mqtt

BROKER = "broker.emqx.io"
PORT = 1883

TOPIC = "m2i2a/tafsut_guard/fog/donnees_validees"


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print("Connection failed:", reason_code)
        return

    print("Connected to EMQX")
    client.subscribe(TOPIC, qos=1)
    print("Subscribed to:", TOPIC)


def on_message(client, userdata, message):
    print("\n[FOG OUTPUT RECEIVED]")
    print(message.payload.decode("utf-8"))


client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="tafsut-fog-test-subscriber"
)

client.on_connect = on_connect
client.on_message = on_message

print("Waiting for Fog messages...")

client.connect(BROKER, PORT, 60)
client.loop_forever()
