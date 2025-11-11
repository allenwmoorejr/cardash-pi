
# CarDash Pi — Flask + MQTT + OBD-II + GPS

This repo powers a Raspberry Pi 4 + 7" touchscreen dashboard:
- Flask UI (blueprint-based) with reverse view
- OBD-II via `obd` (ELM327 USB/BLE)
- GPS via `gpsd`
- MQTT publishing
- Prometheus `/metrics` for Grafana
- GPIO inputs (ignition, reverse, headlights, fog)
- systemd service + kiosk autostart

See `config.yml` for pin/host settings.
# cardash-pi
