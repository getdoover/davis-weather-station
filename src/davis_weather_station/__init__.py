from typing import Any

from pydoover.cloud.processor import run_app

from .application import DavisWeatherStationApplication
from .app_config import DavisWeatherStationConfig


def handler(event: dict[str, Any], context):
    """Lambda handler entry point."""
    DavisWeatherStationConfig.clear_elements()
    run_app(
        DavisWeatherStationApplication(config=DavisWeatherStationConfig()),
        event,
        context,
    )
