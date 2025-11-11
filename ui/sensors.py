
import os, glob
try:
    from gpiozero import DigitalInputDevice
except Exception:
    DigitalInputDevice = None

from services.config import load_config
from services.ignition_watch import IgnitionWatch

class Sensors:
    def __init__(self):
        self.cfg = load_config(os.environ.get("CARDASH_CONFIG", "config.yml"))
        pins = self.cfg.get("gpio", {})
        self._p_rev = pins.get("reverse_pin", 22)
        self._p_lit = pins.get("light_pin", 27)
        self._p_fog = pins.get("fog_pin", 23)
        self._d_rev = self._in(self._p_rev)
        self._d_lit = self._in(self._p_lit)
        self._d_fog = self._in(self._p_fog)
        self._ign = IgnitionWatch(self.cfg.get("ignition", {}))
        self._w1 = self._find_w1()

    def _in(self, pin):
        if not DigitalInputDevice: return None
        try: return DigitalInputDevice(pin, pull_up=True)
        except Exception: return None

    def _val(self, dev):
        if dev is None: return None
        try: return bool(dev.value)
        except Exception: return None

    def get_reverse_status(self): return self._val(self._d_rev)
    def get_light_status(self): return self._val(self._d_lit)
    def get_fog_light_status(self): return self._val(self._d_fog)
    def get_boot_status(self): return self._ign.state()

    def _find_w1(self):
        base = "/sys/bus/w1/devices/"
        if not os.path.isdir(base): return None
        c = glob.glob(os.path.join(base, "28-*", "w1_slave"))
        return c[0] if c else None

    def get_external_temp(self):
        if not self._w1 or not os.path.exists(self._w1): return None
        try:
            with open(self._w1, "r") as f: data = f.read()
            if "YES" not in data: return None
            tpos = data.rfind("t=")
            if tpos == -1: return None
            milli = int(data[tpos+2:].strip())
            return round(milli/1000.0, 1)
        except Exception:
            return None
