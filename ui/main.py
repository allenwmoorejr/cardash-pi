
from flask import Blueprint, render_template, current_app as app
from datetime import datetime
from .sensors import Sensors
from .reverse import reverse

main_blueprint = Blueprint("main", __name__)

@main_blueprint.route("/")
def show():
    app.logger.info("Starting to retrieve core data")
    sensors = Sensors()

    if sensors.get_reverse_status():
        return reverse()

    now = datetime.now()
    result = {
        "temperature": sensors.get_external_temp(),
        "boot": sensors.get_boot_status(),
        "light": sensors.get_light_status(),
        "fog": sensors.get_fog_light_status(),
        "time": now.strftime("%H:%M"),
        "date": now.strftime("%A %d %B %Y"),
    }
    app.logger.info("Finished retrieving core data")
    app.logger.debug(f"Core data: {result}")
    return render_template("main.html", **result)
