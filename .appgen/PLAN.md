# Build Plan

## App Summary
- Name: davis-weather-station
- Type: processor
- Description: Uses the Davis WeatherLink v2 API to poll current weather conditions from configured Davis weather stations and display the data in the Doover Web interface. Configuration defines which stations are connected via API credentials and station IDs.

## External Integration
- Service: Davis WeatherLink v2 API
- Documentation: https://weatherlink.github.io/v2-api/
- Authentication: API Key (query parameter `api-key`) + API Secret (header `X-Api-Secret`)
- Base URL: `https://api.weatherlink.com/v2`

### API Details

**Key Endpoints Used:**
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/stations` | GET | List all stations accessible to the API key |
| `/current/{station-id}` | GET | Get current weather conditions for a station |
| `/sensors/{sensor-ids}` | GET | Get metadata for specific sensors |
| `/sensor-catalog` | GET | Get catalog of all sensor types |

**Authentication:**
- `api-key` query parameter: unique API Key identifying the user
- `X-Api-Secret` header: secret key for authentication
- Credentials are generated at weatherlink.com/account ("Generate v2 Key")
- If the API Secret is compromised, regenerate via account settings (key stays the same, secret changes)

**Response Structure:**
```json
{
  "station_id": 12345,
  "sensors": [
    {
      "lsid": 67890,
      "sensor_type": 45,
      "data_structure_type": 6,
      "data": [
        {
          "ts": 1698765432,
          "temp": 72.5,
          "hum": 55.0,
          "wind_speed_last": 5.2,
          "wind_dir_last": 180,
          "bar_sea_level": 30.12,
          "rain_rate_last_in": 0.0,
          "solar_rad": 450,
          "uv_index": 3.5,
          "dew_point": 55.2,
          "heat_index": 73.1,
          "wind_chill": 72.5
        }
      ]
    }
  ],
  "generated_at": 1698765432
}
```

**Data Structure Types:**
- Types 1-5: WeatherLinkIP / Vantage Connect
- Types 6-9, 14: EnviroMonitor (ISS current/archive, non-ISS, health)
- Types 10-13, 15: WeatherLink Live (ISS/non-ISS current/archive, health)
- Types 16-18: AirLink (current/archive/health)
- Types 19-27: WeatherLink Console (barometer, temp/humidity, ISS, leaf/soil)

**Common Weather Data Fields:**
- Temperature: `temp`, dew point, heat index, wind chill, wet bulb
- Humidity: `hum`
- Wind: wind speed (current, average, high), wind direction, wind run
- Precipitation: `rainfall_in`, `rainfall_mm`, rain rate, rain storm data
- Barometric pressure: absolute, sea level, trend
- Solar/UV: solar radiation, UV index, UV dose
- Calculated: THW index, THSW index, air density

**Station Identification:**
- Both integer (`station_id`) and UUID (`station_id_uuid`) formats accepted
- Station ID differs from legacy Device ID/DID format

## Data Flow
- **Inputs:**
  - Schedule trigger (periodic polling of WeatherLink API)
  - Channel messages (optional: to receive commands or config changes from devices)
- **Processing:**
  1. On schedule trigger, iterate through configured station IDs
  2. For each station, call `/current/{station-id}` to get latest conditions
  3. Parse the sensor data array, matching `data_structure_type` to extract weather fields
  4. Update UI variables with current readings per station
  5. Update connection status (ping_connection) to show last data received
  6. Store last readings in tags for persistence
- **Outputs:**
  - UI variable updates (weather data displayed on device pages)
  - Tags (persisted last readings, last poll time, error state)
  - Connection status updates (online/offline based on API response)

## Configuration Schema
| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| api_key | String | yes | - | WeatherLink v2 API Key |
| api_secret | String | yes | - | WeatherLink v2 API Secret |
| station_id | String | yes | - | Station ID to poll (integer or UUID format) |
| poll_interval | Enum | no | "rate(5 minutes)" | How often to poll the WeatherLink API |
| temperature_unit | Enum | no | "fahrenheit" | Display unit for temperature ("fahrenheit" or "celsius") |
| subscription | ManySubscriptionConfig | - | - | Channel subscriptions (for receiving commands) |
| schedule | ScheduleConfig | - | - | Schedule trigger configuration |

### Subscriptions
- Channel pattern: `cmds` (optional, for receiving manual refresh commands)
- Message types: command messages to trigger immediate data refresh

### Schedule
- Interval: `rate(5 minutes)` (default, configurable via `poll_interval`)
- Purpose: Periodically poll the WeatherLink v2 API for current conditions

## Event Handlers
| Handler | Trigger | Description |
|---------|---------|-------------|
| setup | Invocation start | Initialize HTTP client, load config, set up UI manager |
| on_schedule | rate(5 minutes) | Poll WeatherLink API for current conditions, update UI and tags |
| on_message_create | Channel message | Handle manual refresh commands from subscribed channels |
| close | Invocation end | Clean up HTTP client resources |

### Handler Details

**setup:**
- Initialize `aiohttp` session for API calls
- Load API credentials from config
- Initialize UI components and register with ui_manager
- Set UI variant to stacked

**on_schedule:**
1. Call `GET /current/{station_id}` with API credentials
2. Parse response: iterate `sensors` array, identify data structure types
3. Extract weather readings (temperature, humidity, wind, rain, pressure, solar/UV)
4. Convert temperature if unit preference is celsius
5. Update UI variables with latest readings
6. Call `ping_connection()` with current timestamp to mark device as online
7. Store readings in tags: `last_readings`, `last_poll_time`
8. Handle errors: set `last_error` tag, update connection status to offline

**on_message_create:**
1. Check channel name for command channel
2. If refresh command received, perform the same poll logic as on_schedule
3. Useful for manual "refresh now" from the Doover interface

**close:**
- Close aiohttp session

## Tags (Output)
| Tag Name | Type | Description |
|----------|------|-------------|
| last_readings | object | Most recent weather data from the station (all sensor values) |
| last_poll_time | string | ISO timestamp of last successful API poll |
| last_error | string/null | Last error message, null if no error |
| station_name | string | Name of the station from API metadata |

## UI Elements (has_ui = true)

### Variables (Display on Device)
| Name | Type | Description |
|------|------|-------------|
| temperature | NumericVariable | Current temperature (precision=1, unit depends on config) |
| humidity | NumericVariable | Current relative humidity (precision=1, unit="%") |
| dew_point | NumericVariable | Current dew point (precision=1) |
| heat_index | NumericVariable | Current heat index (precision=1) |
| wind_chill | NumericVariable | Current wind chill (precision=1) |
| wind_speed | NumericVariable | Current wind speed (precision=1, unit="mph") |
| wind_direction | NumericVariable | Current wind direction (precision=0, unit="°") |
| barometric_pressure | NumericVariable | Sea level barometric pressure (precision=2, unit="inHg") |
| rain_rate | NumericVariable | Current rain rate (precision=2, unit="in/hr") |
| rainfall_daily | NumericVariable | Daily rainfall total (precision=2, unit="in") |
| solar_radiation | NumericVariable | Solar radiation (precision=0, unit="W/m²") |
| uv_index | NumericVariable | UV index (precision=1) |
| station_name | TextVariable | Name of the connected station |
| last_update | DateTimeVariable | Timestamp of last successful data update |
| connection_status | TextVariable | Current connection status to WeatherLink API |

### UI Structure
- Top-level variables: station_name, connection_status, last_update
- **Temperature & Humidity** submodule: temperature, humidity, dew_point, heat_index, wind_chill
- **Wind** submodule: wind_speed, wind_direction
- **Barometer** submodule: barometric_pressure
- **Precipitation** submodule: rain_rate, rainfall_daily
- **Solar & UV** submodule: solar_radiation, uv_index

### Range Coloring
- temperature: blue (< 32°F), green (32-85°F), red (> 85°F)
- humidity: red (< 20%), green (20-80%), yellow (> 80%)
- uv_index: green (0-2), yellow (3-5), orange (6-7), red (8+)
- wind_speed: green (0-15), yellow (15-30), red (> 30)

### Actions
| Name | Type | Description |
|------|------|-------------|
| refresh_now | Action | Manually trigger an immediate data refresh |

## Documentation Chunks

### Required Chunks
- `config-schema.md` - Configuration types and patterns (String, Boolean, Enum, ManySubscriptionConfig, ScheduleConfig)
- `cloud-handler.md` - Handler and event patterns (on_schedule, on_message_create, setup/close)
- `cloud-project.md` - Project setup, build.sh, package.zip deployment
- `processor-features.md` - ManySubscriptionConfig, ScheduleConfig, UI management, connection status, ping_connection

### Recommended Chunks
- `docker-ui.md` - UI component patterns (Variables, Actions, Submodules, Range coloring) -- same API for processors
- `tags-channels.md` - Tag persistence patterns (set_tag, get_tag for storing last readings)

### Discovery Keywords
subscription, schedule, rate, ui_manager, push_async, ping_connection, connection, NumericVariable, TextVariable, DateTimeVariable, Submodule, Action, aiohttp, api_key, set_tag, get_tag

## Implementation Notes

### Source File Restructuring
The current source files are from the Docker device app template and must be completely rewritten for the processor pattern:
- `__init__.py` - Change from `pydoover.docker.run_app` to `pydoover.cloud.processor.run_app` with a `handler()` function
- `application.py` - Change from `pydoover.docker.Application` to `pydoover.cloud.processor.Application` with event handlers instead of `main_loop`
- `app_config.py` - Replace template config with WeatherLink API config fields, add `ManySubscriptionConfig` and `ScheduleConfig`
- `app_ui.py` - Replace template UI with weather-specific variables, submodules, and range coloring
- `app_state.py` - Remove entirely (state machines are a Docker app pattern, not needed for this processor)

### External Packages Needed
- `aiohttp` - For async HTTP requests to the WeatherLink v2 API (already in dev dependencies, move to main dependencies)
- `pydoover>=0.4.13` - Already present

### pyproject.toml Changes
- Add `aiohttp` to main dependencies (currently only in dev group)
- Remove `transitions` dependency (state machine library, not needed for processor)
- Update description
- Change entry point from `doover-app-run` to remove it (processors use handler, not a run command)

### Build Script
- Add `build.sh` to project root for creating `package.zip` deployment artifact
- Add `packages_export/`, `package.zip`, `requirements.txt` to `.gitignore`

### Key Patterns to Follow
- Use `async with aiohttp.ClientSession()` in setup/close for connection pooling within an invocation
- All tag operations are async in cloud apps (`await self.set_tag()`, `await self.get_tag()`)
- Use `self.ui_manager.push_async()` to push UI updates to connected clients
- Use `self.ping_connection()` to update device connection status after successful API calls
- Handle API errors gracefully -- set error tags, do not re-raise to avoid Lambda retries for transient failures
- Temperature conversion: if celsius selected, convert from Fahrenheit (API returns °F) using `(f - 32) * 5/9`
- Parse sensor data by `data_structure_type` to handle different station types correctly
- Store API credentials securely via Doover config (not hardcoded)

### Error Handling Strategy
- Wrap API calls in try/except
- On HTTP errors (non-200): log error, set `last_error` tag, keep previous readings in UI
- On network timeout: log, set error tag, connection status to "Offline"
- On invalid/empty response: log warning, skip update
- Never re-raise exceptions for transient API failures (avoid Lambda retry storms)

### Rate Limiting
- WeatherLink API has rate limits (not explicitly documented in numbers)
- Default 5-minute poll interval is conservative and should be well within limits
- Do not poll more frequently than once per minute
