import paho.mqtt.client as mqtt
import threading
import queue

class MQTTClient:
    def __init__(self, broker, port, topic):
        self.broker = broker
        self.port = port
        self.topic = topic
        self.data_queue = queue.Queue()
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
        self.client.on_message = self.on_message

    def on_message(self, client, userdata, msg):
        """Callback for when a message is received."""
        payload = msg.payload.decode("utf-8")
        self.data_queue.put(payload)

    def connect(self):
        """Connect to the MQTT broker."""
        self.client.connect(self.broker, self.port, 60)
        self.client.subscribe(self.topic)

    def start(self):
        """Start the MQTT client loop in a background thread."""
        self.connect()
        thread = threading.Thread(target=self.client.loop_forever)
        thread.daemon = True
        thread.start()
