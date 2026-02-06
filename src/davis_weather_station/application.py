import logging
from datetime import datetime, timezone, timedelta

import aiohttp

from pydoover.cloud.processor import Application, MessageCreateEvent
from pydoover.cloud.processor.types import ConnectionStatus, ScheduleEvent
from pydoover.ui import ApplicationVariant

from .app_config import DavisWeatherStationConfig
from .app_ui import DavisWeatherStationUI

log = logging.getLogger(__name__)

WEATHERLINK_BASE_URL = "https://api.weatherlink.com/v2"


class DavisWeatherStationApplication(Application):
    config: DavisWeatherStationConfig

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ui: DavisWeatherStationUI | None = None
        self.session: aiohttp.ClientSession | None = None

    async def setup(self):
        """Initialize HTTP client, load config, set up UI."""
        self.session = aiohttp.ClientSession()

        self.ui = DavisWeatherStationUI()

        # Set temperature unit labels based on config
        use_celsius = self.config.temperature_unit.value == "celsius"
        self.ui.set_temperature_unit(use_celsius)

        self.ui_manager.add_children(*self.ui.fetch())
        self.ui_manager.set_variant(ApplicationVariant.stacked)

    async def close(self):
        """Clean up HTTP client resources."""
        if self.session and not self.session.closed:
            await self.session.close()

    async def on_schedule(self, event: ScheduleEvent):
        """Poll WeatherLink API for current conditions on schedule."""
        await self._poll_station()

    async def on_message_create(self, event: MessageCreateEvent):
        """Handle manual refresh commands from subscribed channels."""
        channel = event.channel_name
        data = event.message.data

        # Handle refresh action from UI
        if channel == "ui_cmds":
            if isinstance(data, dict) and data.get("name") == "refresh_now":
                log.info("Manual refresh triggered via UI action")
                await self._poll_station()
                return

        # Handle refresh command from command channel
        if channel == "cmds":
            if isinstance(data, dict) and data.get("command") == "refresh":
                log.info("Manual refresh triggered via command channel")
                await self._poll_station()
                return

    async def _poll_station(self):
        """Poll the WeatherLink API for current conditions and update UI."""
        api_key = self.config.api_key.value
        api_secret = self.config.api_secret.value
        station_id = self.config.station_id.value

        if not api_key or not api_secret or not station_id:
            log.warning("Missing API credentials or station ID in config")
            await self.set_tag("last_error", "Missing API credentials or station ID")
            self.ui.connection_status.update("Not Configured")
            await self.ui_manager.push_async()
            return

        use_celsius = self.config.temperature_unit.value == "celsius"

        url = f"{WEATHERLINK_BASE_URL}/current/{station_id}"
        params = {"api-key": api_key}
        headers = {"X-Api-Secret": api_secret}

        try:
            async with self.session.get(url, params=params, headers=headers, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                if resp.status != 200:
                    error_text = await resp.text()
                    error_msg = f"API returned HTTP {resp.status}: {error_text[:200]}"
                    log.error(error_msg)
                    await self.set_tag("last_error", error_msg)
                    self.ui.connection_status.update("Error")
                    await self.ui_manager.push_async()
                    return

                data = await resp.json()

        except aiohttp.ClientError as e:
            error_msg = f"Network error: {str(e)}"
            log.error(error_msg)
            await self.set_tag("last_error", error_msg)
            self.ui.connection_status.update("Offline")
            await self.ui_manager.push_async()
            return
        except Exception as e:
            error_msg = f"Unexpected error polling API: {str(e)}"
            log.error(error_msg)
            await self.set_tag("last_error", error_msg)
            self.ui.connection_status.update("Error")
            await self.ui_manager.push_async()
            return

        # Parse sensor data from the response
        weather_data = self._extract_weather_data(data)

        if weather_data is None:
            log.warning("No weather data found in API response")
            await self.set_tag("last_error", "No weather data in API response")
            self.ui.connection_status.update("No Data")
            await self.ui_manager.push_async()
            return

        # Update UI with weather data
        self.ui.update_weather(weather_data, use_celsius=use_celsius)
        self.ui.connection_status.update("Online")

        # Update station name if available
        station_name = self._extract_station_name(data)
        if station_name:
            self.ui.station_name.update(station_name)
            await self.set_tag("station_name", station_name)

        # Push UI updates
        await self.ui_manager.push_async()

        # Update connection status
        now = datetime.now(timezone.utc)
        await self.ping_connection(
            online_at=now,
            connection_status=ConnectionStatus.periodic_unknown,
            offline_at=now + timedelta(minutes=15),
        )

        # Store readings in tags
        await self.set_tag("last_readings", weather_data)
        await self.set_tag("last_poll_time", now.isoformat())
        await self.set_tag("last_error", None)

        log.info("Successfully polled station %s", station_id)

    def _extract_weather_data(self, api_response: dict) -> dict | None:
        """Extract weather data from the WeatherLink API response.

        Iterates through all sensors and their data records, merging
        weather fields into a single dict. Handles multiple data structure
        types (ISS, non-ISS, barometer, etc.).
        """
        sensors = api_response.get("sensors", [])
        if not sensors:
            return None

        merged = {}

        for sensor in sensors:
            data_records = sensor.get("data", [])
            if not data_records:
                continue

            # Use the most recent data record
            record = data_records[0]

            # Merge all weather fields from this sensor
            for key, value in record.items():
                if key == "ts":
                    # Keep the most recent timestamp
                    if "ts" not in merged or value > merged["ts"]:
                        merged["ts"] = value
                    continue

                if value is not None and key not in merged:
                    merged[key] = value

        return merged if merged else None

    def _extract_station_name(self, api_response: dict) -> str | None:
        """Try to extract a station name from the API response."""
        # The /current endpoint may include station_name in some responses
        name = api_response.get("station_name")
        if name:
            return name

        # Fall back to station_id as label
        station_id = api_response.get("station_id")
        if station_id:
            return f"Station {station_id}"

        return None
