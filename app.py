
import os, time, threading, queue
from datetime import datetime
from flask import Flask, jsonify
from prometheus_client import Gauge, generate_latest, CONTENT_TYPE_LATEST
import psutil

from services.config import load_config
from services.mqtt_client import MqttClient
from services.obd_reader import OBDWorker
from services.gps_reader import GPSWorker
from services.ignition_watch import IgnitionWatch

from ui.main import main_blueprint

app = Flask(__name__, static_folder="static", template_folder="templates")
CONFIG = load_config(os.environ.get("CARDASH_CONFIG", "config.yml"))

g_cpu = Gauge("cardash_cpu_percent", "CPU percent")
g_mem = Gauge("cardash_mem_percent", "Memory percent")
g_temp = Gauge("cardash_cpu_temp_c", "CPU temperature C")
g_speed = Gauge("cardash_vehicle_speed_kph", "Vehicle speed (kph)")
g_rpm = Gauge("cardash_vehicle_rpm", "Engine RPM")
g_coolant = Gauge("cardash_coolant_temp_c", "Coolant temperature C")
g_gps_fix = Gauge("cardash_gps_has_fix", "GPS fix (1 yes, 0 no)")
g_gps_speed = Gauge("cardash_gps_speed_kph", "GPS speed kph")

event_q = queue.Queue(maxsize=100)

mqtt = MqttClient(CONFIG["mqtt"])
obd_worker = OBDWorker(CONFIG["obd"], mqtt, event_q, g_rpm, g_speed, g_coolant)
gps_worker = GPSWorker(CONFIG["gps"], mqtt, event_q, g_gps_fix, g_gps_speed)
ignition_watch = IgnitionWatch(CONFIG["ignition"])

def sys_metrics_loop():
    while True:
        try:
            g_cpu.set(psutil.cpu_percent(interval=1))
            g_mem.set(psutil.virtual_memory().percent)
            temp_c = None
            try:
                with open("/sys/class/thermal/thermal_zone0/temp") as f:
                    temp_c = int(f.read().strip()) / 1000.0
            except Exception:
                pass
            if temp_c is not None:
                g_temp.set(temp_c)
            mqtt.publish_status({
                "ts": datetime.utcnow().isoformat()+"Z",
                "cpu_percent": psutil.cpu_percent(),
                "mem_percent": psutil.virtual_memory().percent,
                "temp_c": temp_c,
                "ignition": ignition_watch.state(),
            })
        except Exception as e:
            print("[sys] metrics error:", e)
        time.sleep(5)

@app.route("/api/status")
def api_status():
    return jsonify({"time": datetime.utcnow().isoformat()+"Z", "ignition": ignition_watch.state()})

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

def start_workers():
    if CONFIG["obd"]["enabled"]:
        threading.Thread(target=obd_worker.run, daemon=True).start()
    if CONFIG["gps"]["enabled"]:
        threading.Thread(target=gps_worker.run, daemon=True).start()
    if CONFIG["ignition"]["enabled"]:
        threading.Thread(target=ignition_watch.run, daemon=True).start()
    threading.Thread(target=sys_metrics_loop, daemon=True).start()

app.register_blueprint(main_blueprint)

if __name__ == "__main__":
    start_workers()
    from waitress import serve
    serve(app, host=CONFIG["ui"]["bind_host"], port=CONFIG["ui"]["bind_port"])
