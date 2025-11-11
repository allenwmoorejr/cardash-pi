
import time
from datetime import datetime
import obd

PIDS = {
    "RPM": obd.commands.RPM,
    "SPEED": obd.commands.SPEED,
    "COOLANT_TEMP": obd.commands.COOLANT_TEMP,
    "THROTTLE_POS": obd.commands.THROTTLE_POS,
}

class OBDWorker:
    def __init__(self, cfg, mqtt, event_q, g_rpm, g_speed, g_coolant):
        self.cfg = cfg; self.mqtt = mqtt
        self.g_rpm = g_rpm; self.g_speed = g_speed; self.g_coolant = g_coolant

    def run(self):
        try:
            port = None if self.cfg.get("port") == "auto" else self.cfg.get("port")
            connection = obd.OBD(port, fast=self.cfg.get("fast", True))
        except Exception as e:
            print("[obd] connection error:", e); return
        if not connection or not connection.is_connected():
            print("[obd] not connected"); return
        print("[obd] connected")
        while True:
            data = {"ts": datetime.utcnow().isoformat()+"Z"}
            try:
                for key, cmd in PIDS.items():
                    resp = connection.query(cmd)
                    if not resp.is_null():
                        data[key] = str(resp.value)
                        if key == "RPM":
                            try: self.g_rpm.set(float(resp.value.magnitude))
                            except: pass
                        if key == "SPEED":
                            try:
                                v = resp.value
                                kph = float(getattr(v, "to", lambda x:x)("kph").magnitude) if hasattr(v, "to") else float(str(v).split(" ")[0])
                                self.g_speed.set(kph)
                            except: pass
                        if key == "COOLANT_TEMP":
                            try: self.g_coolant.set(float(getattr(resp.value, "magnitude", resp.value)))
                            except: pass
                self.mqtt.publish_obd(data)
            except Exception as e:
                print("[obd] read error:", e)
            time.sleep(1.0)
