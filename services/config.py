
import yaml
from pathlib import Path

DEFAULTS = {
    "mqtt": {"host":"127.0.0.1","port":1883,"username":"","password":"","topic_prefix":"car/cardash"},
    "obd": {"enabled": True, "port": "auto", "fast": True},
    "gps": {"enabled": True},
    "ignition": {"enabled": False, "gpio_pin": 17},
    "gpio": {"reverse_pin": 22, "light_pin": 27, "fog_pin": 23},
    "ui": {"bind_host":"0.0.0.0","bind_port":8581,"fullscreen":True,"title":"CarDash"}
}

def deep_merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            deep_merge(a[k], v)
        else:
            a[k] = v
    return a

def load_config(path: str):
    cfg = DEFAULTS.copy()
    p = Path(path)
    if p.exists():
        with p.open() as f:
            user = yaml.safe_load(f) or {}
        deep_merge(cfg, user)
    return cfg
