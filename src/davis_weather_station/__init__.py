from pydoover.docker import run_app

from .application import DavisWeatherStationApplication
from .app_config import DavisWeatherStationConfig

def main():
    """
    Run the application.
    """
    run_app(DavisWeatherStationApplication(config=DavisWeatherStationConfig()))
