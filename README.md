# Davis Weather Station

<img src="https://raw.githubusercontent.com/getdoover/davis-weather-station/main/assets/icon.png" alt="App Icon" style="max-width: 100px;">

**Connects Davis WeatherLink stations to the Doover platform, displaying real-time weather conditions in your web interface.**

[![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com/getdoover/davis-weather-station)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](https://github.com/getdoover/davis-weather-station/blob/main/LICENSE)

[Getting Started](#getting-started) | [Configuration](#configuration) | [Developer](https://github.com/getdoover/davis-weather-station/blob/main/DEVELOPMENT.md) | [Need Help?](#need-help)

<br/>

## Overview

The Davis Weather Station processor integrates Davis Instruments weather stations with the Doover IoT platform via the WeatherLink v2 API. It periodically polls the WeatherLink cloud service for current conditions and presents them as a rich, real-time dashboard within the Doover web interface.

Davis weather stations are widely used for agricultural, environmental, and facility monitoring. This processor eliminates the need for local data loggers or custom integrations by pulling data directly from the WeatherLink cloud, making it available alongside all your other Doover-managed devices and sensors.

Configuration is straightforward: provide your WeatherLink API credentials and station ID, choose a polling interval, and the processor takes care of the rest. Temperature readings can be displayed in either Fahrenheit or Celsius. A manual refresh action is also available in the UI for on-demand updates.

### Features

- Real-time weather data from Davis WeatherLink v2 API
- Comprehensive sensor coverage: temperature, humidity, dew point, heat index, wind chill, wind speed/direction, barometric pressure, rain rate, daily rainfall, solar radiation, and UV index
- Configurable polling interval (1 minute to 1 hour)
- Fahrenheit or Celsius temperature display
- Color-coded value ranges for quick visual assessment (temperature, humidity, wind speed, UV index)
- Manual refresh action for on-demand data updates
- Automatic connection status monitoring with offline detection
- Graceful error handling for API failures, network issues, and missing data

<br/>

## Getting Started

### Prerequisites

1. A **Davis Instruments weather station** connected to a WeatherLink data logger with cloud connectivity
2. A **WeatherLink v2 API account** with an API Key and API Secret (obtain from [WeatherLink Developer Portal](https://www.weatherlink.com/account))
3. Your **Station ID** (found in your WeatherLink account or via the WeatherLink v2 API stations endpoint)
4. A **Doover account** with permissions to add processors

### Installation

1. In the Doover platform, navigate to the device or agent where you want to add weather data
2. Add the **Davis Weather Station** processor from the app library
3. Configure the required settings (API Key, API Secret, Station ID)
4. Set your preferred polling interval and temperature unit

### Quick Start

1. Add the processor to your Doover agent
2. Enter your WeatherLink API Key and API Secret
3. Enter your Station ID
4. Save the configuration -- weather data will appear within the first polling cycle (default: 5 minutes)

<br/>

## Configuration

| Setting | Description | Default |
|---------|-------------|---------|
| **API Key** | WeatherLink v2 API Key. Obtained from the WeatherLink Developer Portal. | *Required* |
| **API Secret** | WeatherLink v2 API Secret. Used to authenticate requests via the `X-Api-Secret` header. | *Required* |
| **Station ID** | The ID of the station to poll. Accepts integer or UUID format. | *Required* |
| **Poll Interval** | How often to poll the WeatherLink API for new data. Options: 1 min, 5 min, 10 min, 15 min, 30 min, 1 hour. | `rate(5 minutes)` |
| **Temperature Unit** | Display unit for all temperature values (temperature, dew point, heat index, wind chill). Options: `fahrenheit`, `celsius`. | `fahrenheit` |
| **Subscription** | A list of channels to subscribe to for receiving commands (e.g., manual refresh). | *Required* |
| **Schedule** | The schedule that triggers periodic polling of the weather station. | *Required* |

### Example Configuration

```json
{
  "api_key": "your-weatherlink-api-key",
  "api_secret": "your-weatherlink-api-secret",
  "station_id": "123456",
  "poll_interval": "rate(5 minutes)",
  "temperature_unit": "celsius",
  "dv_proc_subscriptions": ["ui_cmds", "cmds"],
  "dv_proc_schedules": "rate(5 minutes)"
}
```

<br/>

## Tags

This processor exposes the following status tags:

| Tag | Description |
|-----|-------------|
| **last_readings** | Dictionary containing the most recent weather data from the API (raw sensor values) |
| **last_poll_time** | ISO 8601 timestamp of the last successful API poll |
| **last_error** | Description of the last error encountered, or `null` if the most recent poll succeeded |
| **station_name** | Name or identifier of the weather station, extracted from the API response |

<br/>

## UI Elements

This processor provides the following UI elements organized into submodules:

**Status**
| Element | Description |
|---------|-------------|
| **Station Name** | Name or identifier of the connected weather station |
| **Connection Status** | Current connection state: Online, Offline, Error, No Data, or Not Configured |
| **Last Update** | Timestamp of the most recent data update |

**Temperature & Humidity**
| Element | Unit | Description |
|---------|------|-------------|
| **Temperature** | °F / °C | Current air temperature (color-coded: blue=cold, green=normal, red=hot) |
| **Humidity** | % | Relative humidity (color-coded: red=low, green=normal, yellow=high) |
| **Dew Point** | °F / °C | Dew point temperature |
| **Heat Index** | °F / °C | Apparent temperature accounting for humidity |
| **Wind Chill** | °F / °C | Apparent temperature accounting for wind |

**Wind**
| Element | Unit | Description |
|---------|------|-------------|
| **Wind Speed** | mph | Current wind speed (color-coded: green=calm, yellow=moderate, red=strong) |
| **Wind Direction** | ° | Wind direction in degrees |

**Barometer**
| Element | Unit | Description |
|---------|------|-------------|
| **Barometric Pressure** | inHg | Sea-level barometric pressure |

**Precipitation**
| Element | Unit | Description |
|---------|------|-------------|
| **Rain Rate** | in/hr | Current rate of rainfall |
| **Daily Rainfall** | in | Accumulated rainfall for the current day |

**Solar & UV**
| Element | Unit | Description |
|---------|------|-------------|
| **Solar Radiation** | W/m² | Current solar radiation intensity |
| **UV Index** | -- | UV index (color-coded: green=low, yellow=moderate, orange=high, red=very high) |

**Actions**
| Element | Description |
|---------|-------------|
| **Refresh Now** | Triggers an immediate poll of the WeatherLink API, bypassing the scheduled interval |

<br/>

## How It Works

1. **Scheduled trigger**: The Doover platform invokes the processor on the configured schedule (default: every 5 minutes).
2. **API request**: The processor authenticates with the WeatherLink v2 API using the configured API Key and API Secret, then requests current conditions for the specified Station ID.
3. **Data extraction**: Sensor data from all attached sensors (ISS, barometer, rain collector, solar/UV) is merged into a single weather data dictionary, using the most recent readings from each sensor.
4. **Unit conversion**: If the temperature unit is set to Celsius, all temperature-related values (temperature, dew point, heat index, wind chill) are converted from Fahrenheit.
5. **UI update**: All UI variables are updated with the latest readings and pushed to the Doover web interface. Connection status is set to "Online" and the offline timer is reset to 15 minutes.
6. **Tag storage**: The raw readings, poll timestamp, and station name are stored as tags for use by other processors or for historical reference.

Manual refreshes can also be triggered via the **Refresh Now** UI action or by sending a `{"command": "refresh"}` message on the `cmds` channel.

<br/>

## Integrations

This processor works with:

- **Davis Instruments Weather Stations** -- Any station supported by the WeatherLink v2 API (Vantage Vue, Vantage Pro2, WeatherLink Live, AirLink, etc.)
- **WeatherLink v2 Cloud API** -- Retrieves current conditions data via the `/v2/current/{station_id}` endpoint
- **Doover Platform** -- Displays weather data in the Doover web interface and exposes tags for downstream processors

<br/>

## Need Help?

- Email: support@doover.com
- [Doover Documentation](https://docs.doover.com)
- [App Developer Documentation](https://github.com/getdoover/davis-weather-station/blob/main/DEVELOPMENT.md)

<br/>

## Version History

### v0.1.0 (Current)
- Initial release
- WeatherLink v2 API integration with current conditions polling
- Full sensor coverage: temperature, humidity, dew point, heat index, wind chill, wind, barometer, rain, solar, UV
- Configurable polling interval and temperature unit
- Color-coded value ranges for key metrics
- Manual refresh action
- Connection status monitoring with automatic offline detection
- Graceful error handling for network and API failures

<br/>

## License

This app is licensed under the [Apache License 2.0](https://github.com/getdoover/davis-weather-station/blob/main/LICENSE).
