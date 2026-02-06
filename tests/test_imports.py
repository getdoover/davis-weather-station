"""
Basic tests for an application.

This ensures all modules are importable and that the config is valid.
"""

def test_import_app():
    from davis_weather_station.application import DavisWeatherStationApplication
    assert DavisWeatherStationApplication

def test_config():
    from davis_weather_station.app_config import DavisWeatherStationConfig

    config = DavisWeatherStationConfig()
    assert isinstance(config.to_dict(), dict)

def test_ui():
    from davis_weather_station.app_ui import DavisWeatherStationUI
    assert DavisWeatherStationUI

def test_state():
    from davis_weather_station.app_state import DavisWeatherStationState
    assert DavisWeatherStationState