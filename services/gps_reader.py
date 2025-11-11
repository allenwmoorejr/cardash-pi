
import time
from datetime import datetime
from gpsdclient import GPSDClient

class GPSWorker:
    def __init__(self, cfg, mqtt, event_q, g_hasfix, g_speed):
        self.cfg = cfg; self.mqtt = mqtt
        self.g_hasfix = g_hasfix; self.g_speed = g_speed

    def run(self):
        try:
            client = GPSDClient(host="127.0.0.1", port=2947)
        except Exception as e:
            print("[gps] connect error:", e); return
        for result in client.dict_stream(filter=["TPV"]):
            try:
                fix = int(result.get("mode", 0) or 0) >= 2
                self.g_hasfix.set(1 if fix else 0)
                speed_kph = 0.0
                if result.get("speed") is not None:
                    speed_kph = float(result["speed"]) * 3.6  # m/s → kph
                self.g_speed.set(speed_kph)
                data = {"ts": datetime.utcnow().isoformat()+"Z", "fix": fix,
                        "lat": result.get("lat"), "lon": result.get("lon"),
                        "alt": result.get("alt"), "speed_kph": speed_kph}
                self.mqtt.publish_gps(data)
            except Exception as e:
                print("[gps] parse error:", e)
            time.sleep(0.5)
