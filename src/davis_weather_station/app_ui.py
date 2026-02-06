from datetime import datetime, timezone

from pydoover import ui


class DavisWeatherStationUI:
    def __init__(self):
        # Top-level variables
        self.station_name = ui.TextVariable("station_name", "Station Name")
        self.connection_status = ui.TextVariable("connection_status", "Connection Status")
        self.last_update = ui.DateTimeVariable("last_update", "Last Update")

        # Temperature & Humidity submodule
        self.temp_humidity = ui.Submodule("temp_humidity", "Temperature & Humidity")
        self.temperature = ui.NumericVariable(
            "temperature",
            "Temperature",
            precision=1,
            unit="\u00b0F",
            ranges=[
                ui.Range("Cold", 0, 32, ui.Colour.blue),
                ui.Range("Normal", 32, 85, ui.Colour.green),
                ui.Range("Hot", 85, 150, ui.Colour.red),
            ],
        )
        self.humidity = ui.NumericVariable(
            "humidity",
            "Humidity",
            precision=1,
            unit="%",
            ranges=[
                ui.Range("Low", 0, 20, ui.Colour.red),
                ui.Range("Normal", 20, 80, ui.Colour.green),
                ui.Range("High", 80, 100, ui.Colour.yellow),
            ],
        )
        self.dew_point = ui.NumericVariable("dew_point", "Dew Point", precision=1)
        self.heat_index = ui.NumericVariable("heat_index", "Heat Index", precision=1)
        self.wind_chill = ui.NumericVariable("wind_chill", "Wind Chill", precision=1)
        self.temp_humidity.add_children(
            self.temperature,
            self.humidity,
            self.dew_point,
            self.heat_index,
            self.wind_chill,
        )

        # Wind submodule
        self.wind = ui.Submodule("wind", "Wind")
        self.wind_speed = ui.NumericVariable(
            "wind_speed",
            "Wind Speed",
            precision=1,
            unit="mph",
            ranges=[
                ui.Range("Calm", 0, 15, ui.Colour.green),
                ui.Range("Moderate", 15, 30, ui.Colour.yellow),
                ui.Range("Strong", 30, 200, ui.Colour.red),
            ],
        )
        self.wind_direction = ui.NumericVariable(
            "wind_direction",
            "Wind Direction",
            precision=0,
            unit="\u00b0",
        )
        self.wind.add_children(self.wind_speed, self.wind_direction)

        # Barometer submodule
        self.barometer = ui.Submodule("barometer", "Barometer")
        self.barometric_pressure = ui.NumericVariable(
            "barometric_pressure",
            "Barometric Pressure",
            precision=2,
            unit="inHg",
        )
        self.barometer.add_children(self.barometric_pressure)

        # Precipitation submodule
        self.precipitation = ui.Submodule("precipitation", "Precipitation")
        self.rain_rate = ui.NumericVariable(
            "rain_rate",
            "Rain Rate",
            precision=2,
            unit="in/hr",
        )
        self.rainfall_daily = ui.NumericVariable(
            "rainfall_daily",
            "Daily Rainfall",
            precision=2,
            unit="in",
        )
        self.precipitation.add_children(self.rain_rate, self.rainfall_daily)

        # Solar & UV submodule
        self.solar_uv = ui.Submodule("solar_uv", "Solar & UV")
        self.solar_radiation = ui.NumericVariable(
            "solar_radiation",
            "Solar Radiation",
            precision=0,
            unit="W/m\u00b2",
        )
        self.uv_index = ui.NumericVariable(
            "uv_index",
            "UV Index",
            precision=1,
            ranges=[
                ui.Range("Low", 0, 3, ui.Colour.green),
                ui.Range("Moderate", 3, 6, ui.Colour.yellow),
                ui.Range("High", 6, 8, ui.Colour.orange),
                ui.Range("Very High", 8, 15, ui.Colour.red),
            ],
        )
        self.solar_uv.add_children(self.solar_radiation, self.uv_index)

        # Action
        self.refresh_now = ui.Action("refresh_now", "Refresh Now")

    def fetch(self):
        """Return top-level UI elements for registration with ui_manager."""
        return (
            self.station_name,
            self.connection_status,
            self.last_update,
            self.temp_humidity,
            self.wind,
            self.barometer,
            self.precipitation,
            self.solar_uv,
            self.refresh_now,
        )

    def update_weather(self, data: dict, use_celsius: bool = False):
        """Update all UI variables from a parsed weather data dict."""
        temp = data.get("temp")
        if temp is not None:
            if use_celsius:
                temp = (temp - 32) * 5 / 9
            self.temperature.update(round(temp, 1))

        hum = data.get("hum")
        if hum is not None:
            self.humidity.update(round(hum, 1))

        dew = data.get("dew_point")
        if dew is not None:
            if use_celsius:
                dew = (dew - 32) * 5 / 9
            self.dew_point.update(round(dew, 1))

        hi = data.get("heat_index")
        if hi is not None:
            if use_celsius:
                hi = (hi - 32) * 5 / 9
            self.heat_index.update(round(hi, 1))

        wc = data.get("wind_chill")
        if wc is not None:
            if use_celsius:
                wc = (wc - 32) * 5 / 9
            self.wind_chill.update(round(wc, 1))

        ws = data.get("wind_speed_last")
        if ws is not None:
            self.wind_speed.update(round(ws, 1))

        wd = data.get("wind_dir_last")
        if wd is not None:
            self.wind_direction.update(round(wd))

        bp = data.get("bar_sea_level")
        if bp is not None:
            self.barometric_pressure.update(round(bp, 2))

        rr = data.get("rain_rate_last_in")
        if rr is not None:
            self.rain_rate.update(round(rr, 2))

        rd = data.get("rainfall_daily_in")
        if rd is not None:
            self.rainfall_daily.update(round(rd, 2))

        sr = data.get("solar_rad")
        if sr is not None:
            self.solar_radiation.update(round(sr))

        uvi = data.get("uv_index")
        if uvi is not None:
            self.uv_index.update(round(uvi, 1))

        self.last_update.update(datetime.now(timezone.utc))

    def set_temperature_unit(self, use_celsius: bool):
        """Update temperature unit label."""
        unit = "\u00b0C" if use_celsius else "\u00b0F"
        self.temperature.unit = unit
        self.dew_point.unit = unit
        self.heat_index.unit = unit
        self.wind_chill.unit = unit
