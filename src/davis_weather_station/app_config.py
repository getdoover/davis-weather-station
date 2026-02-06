from pathlib import Path

from pydoover import config
from pydoover.cloud.processor import ManySubscriptionConfig, ScheduleConfig


class DavisWeatherStationConfig(config.Schema):
    def __init__(self):
        self.api_key = config.String(
            "API Key",
            description="WeatherLink v2 API Key",
        )

        self.api_secret = config.String(
            "API Secret",
            description="WeatherLink v2 API Secret",
        )

        self.station_id = config.String(
            "Station ID",
            description="Station ID to poll (integer or UUID format)",
        )

        self.poll_interval = config.Enum(
            "Poll Interval",
            choices=[
                "rate(1 minutes)",
                "rate(5 minutes)",
                "rate(10 minutes)",
                "rate(15 minutes)",
                "rate(30 minutes)",
                "rate(1 hours)",
            ],
            default="rate(5 minutes)",
            description="How often to poll the WeatherLink API",
        )

        self.temperature_unit = config.Enum(
            "Temperature Unit",
            choices=["fahrenheit", "celsius"],
            default="fahrenheit",
            description="Display unit for temperature values",
        )

        self.subscription = ManySubscriptionConfig()
        self.schedule = ScheduleConfig()


def export():
    """Export configuration schema to doover_config.json."""
    DavisWeatherStationConfig().export(
        Path(__file__).parents[2] / "doover_config.json",
        "davis_weather_station",
    )


if __name__ == "__main__":
    export()
