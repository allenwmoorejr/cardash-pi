
import time
try:
    from gpiozero import DigitalInputDevice
except Exception:
    DigitalInputDevice = None

class IgnitionWatch:
    def __init__(self, cfg):
        self.enabled = cfg.get("enabled", False)
        self.pin = cfg.get("gpio_pin", 17)
        self.dev = None
        if self.enabled and DigitalInputDevice:
            try:
                self.dev = DigitalInputDevice(self.pin, pull_up=True)
            except Exception as e:
                print(f"[ignition] gpio init error: {e}")
        self._state = False

    def state(self):
        if not self.enabled or self.dev is None:
            return None
        try:
            self._state = bool(self.dev.value)
        except Exception:
            pass
        return self._state

    def run(self):
        if not self.enabled or self.dev is None:
            return
        while True:
            _ = self.state()
            time.sleep(1)
