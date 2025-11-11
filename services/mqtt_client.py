
import json, time
import paho.mqtt.client as mqtt

class MqttClient:
    def __init__(self, cfg):
        self.cfg = cfg
        self.client = mqtt.Client(client_id=f"cardash-{int(time.time())}")
        if cfg.get("username"):
            self.client.username_pw_set(cfg["username"], cfg.get("password",""))
        self.client.connect_async(cfg["host"], cfg["port"], 60)
        self.client.loop_start()
        self.prefix = cfg.get("topic_prefix", "car/cardash")

    def publish(self, suffix, payload):
        topic = f"{self.prefix}/{suffix}".strip("/")
        try:
            self.client.publish(topic, json.dumps(payload), qos=0, retain=False)
        except Exception as e:
            print("[mqtt] publish error:", e)

    def publish_status(self, payload): self.publish("status", payload)
    def publish_obd(self, payload): self.publish("obd", payload)
    def publish_gps(self, payload): self.publish("gps", payload)
