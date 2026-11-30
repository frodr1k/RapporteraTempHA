"""Report Temperature to Temperatur.nu integration."""
import logging
from datetime import datetime, timedelta
import statistics

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_interval
import aiohttp

from .const import (
    DOMAIN,
    AGGREGATION_MIN,
    AGGREGATION_MEAN,
    POWER_SOURCE_NONE,
    POWER_SOURCE_BATTERY,
    POWER_SOURCE_MAINS,
    POWER_SOURCE_VOLTAGE,
    DEFAULT_VIA,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Report Temperature from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    # Initialize status tracking
    hass.data[DOMAIN][entry.entry_id] = {
        "config": entry.data,
        "last_update_status": "pending",
        "last_update_message": "Waiting for first report",
        "last_update_time": None,
        "last_temperature": None,
        "last_reported_temperature": None,
        "last_reported_battery": None,
        "active_sensor": None,
        "sensor_temperatures": {},
    }

    async def report_temperature(now):
        """Report temperature to Temperatur.nu."""
        # Keep config synced if updated via OptionsFlow
        hass.data[DOMAIN][entry.entry_id]["config"] = entry.data

        # Support both old (single) and new (multiple) sensor format
        sensor_ids = entry.data.get("sensor_entity_ids", [entry.data.get("sensor_entity_id")])
        if not isinstance(sensor_ids, list):
            sensor_ids = [sensor_ids]

        hash_code = entry.data.get("hash_code")
        if not hash_code:
            _LOGGER.error("No hash_code found in configuration")
            return

        aggregation_method = entry.data.get("aggregation_method", AGGREGATION_MIN)

        # Collect temperatures from all sensors
        temperatures = []
        sensor_temps = {}

        for sensor_id in sensor_ids:
            if not sensor_id:
                continue

            state = hass.states.get(sensor_id)
            if state is None:
                _LOGGER.warning("Sensor %s not found", sensor_id)
                continue

            if state.state in ["unavailable", "unknown", "none", None]:
                _LOGGER.warning("Sensor %s is %s", sensor_id, state.state)
                continue

            try:
                temperature = float(state.state)
                temperatures.append(temperature)
                sensor_temps[sensor_id] = round(temperature, 1)
            except (ValueError, TypeError) as err:
                _LOGGER.warning(
                    "Invalid temperature value from sensor %s: %s (error: %s)",
                    sensor_id,
                    state.state,
                    err,
                )
                continue

        hass.data[DOMAIN][entry.entry_id]["sensor_temperatures"] = sensor_temps

        if not temperatures:
            msg = "No valid temperature readings from any sensor"
            _LOGGER.warning(msg)
            hass.data[DOMAIN][entry.entry_id]["last_update_status"] = "failed"
            hass.data[DOMAIN][entry.entry_id]["last_update_message"] = msg
            hass.data[DOMAIN][entry.entry_id]["last_update_time"] = datetime.now()
            return

        def get_b_param_for_sensor(sensor_id: str) -> str | None:
            """Return formatted 'b' parameter for a specific temperature sensor."""
            power_cfg = entry.data.get("sensor_power_config", {}).get(sensor_id, {})
            power_source = power_cfg.get("power_source", POWER_SOURCE_NONE)
            battery_sensor_id = power_cfg.get("battery_sensor_entity_id")

            if power_source == POWER_SOURCE_MAINS:
                return "nat"

            if power_source in (POWER_SOURCE_BATTERY, POWER_SOURCE_VOLTAGE) and battery_sensor_id:
                b_state = hass.states.get(battery_sensor_id)
                if b_state is None or b_state.state in ["unavailable", "unknown", "none", None]:
                    _LOGGER.warning("Battery/voltage sensor %s is unavailable", battery_sensor_id)
                    return None
                try:
                    val = float(b_state.state)
                    if power_source == POWER_SOURCE_BATTERY:
                        return str(max(0, min(100, int(round(val)))))
                    return f"{val:.2f}v"
                except (ValueError, TypeError) as err:
                    _LOGGER.warning(
                        "Invalid battery/voltage value from %s: %s (%s)",
                        battery_sensor_id,
                        b_state.state,
                        err,
                    )
            return None

        # Calculate aggregated temperature and matching 'b' parameter
        active_sensor_id = None
        b_param = None

        if aggregation_method == AGGREGATION_MEAN:
            aggregated_temp = round(statistics.mean(temperatures), 1)
            # For mean: report lowest battery level if any battery sensors exist, otherwise 'nat' if all are mains
            battery_vals = []
            mains_count = 0
            for sid in sensor_temps:
                val = get_b_param_for_sensor(sid)
                if val == "nat":
                    mains_count += 1
                elif val is not None and val.isdigit():
                    battery_vals.append(int(val))
            if battery_vals:
                b_param = str(min(battery_vals))
            elif mains_count == len(sensor_temps) and mains_count > 0:
                b_param = "nat"
        else:
            # AGGREGATION_MIN: pick the sensor with the lowest temperature and its power/battery config
            active_sensor_id = min(sensor_temps, key=sensor_temps.get)
            aggregated_temp = sensor_temps[active_sensor_id]
            b_param = get_b_param_for_sensor(active_sensor_id)

        hass.data[DOMAIN][entry.entry_id]["last_temperature"] = aggregated_temp
        hass.data[DOMAIN][entry.entry_id]["active_sensor"] = active_sensor_id

        # Format temperature with dot as decimal separator
        temp_formatted = f"{aggregated_temp:.1f}"
        url = f"https://www.temperatur.nu/rapportera.php?hash={hash_code}&t={temp_formatted}&via={DEFAULT_VIA}"
        if b_param is not None:
            url += f"&b={b_param}"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=10) as response:
                    response_text = await response.text()

                    if response.status == 200:
                        msg = (
                            f"Successfully reported {temp_formatted}°C"
                            f"{f' (b={b_param})' if b_param else ''} "
                            f"({aggregation_method} of {len(temperatures)} sensor(s)). "
                            f"Server response: {response_text}"
                        )
                        _LOGGER.info(msg)
                        _LOGGER.debug("URL used: %s", url)
                        hass.data[DOMAIN][entry.entry_id]["last_update_status"] = "success"
                        hass.data[DOMAIN][entry.entry_id]["last_update_message"] = response_text
                        hass.data[DOMAIN][entry.entry_id]["last_reported_temperature"] = aggregated_temp
                        hass.data[DOMAIN][entry.entry_id]["last_reported_battery"] = b_param
                    else:
                        msg = f"Failed with HTTP {response.status}. Response: {response_text}. URL: {url}"
                        _LOGGER.error(msg)
                        hass.data[DOMAIN][entry.entry_id]["last_update_status"] = "failed"
                        hass.data[DOMAIN][entry.entry_id]["last_update_message"] = msg

                    hass.data[DOMAIN][entry.entry_id]["last_update_time"] = datetime.now()

        except Exception as err:
            msg = f"Error reporting temperature: {err}. URL: {url}"
            _LOGGER.error(msg)
            hass.data[DOMAIN][entry.entry_id]["last_update_status"] = "failed"
            hass.data[DOMAIN][entry.entry_id]["last_update_message"] = msg
            hass.data[DOMAIN][entry.entry_id]["last_update_time"] = datetime.now()

    interval_minutes = entry.data.get("interval", 5)
    interval = timedelta(minutes=interval_minutes)

    entry.async_on_unload(
        async_track_time_interval(hass, report_temperature, interval)
    )

    sensor_count = len(entry.data.get("sensor_entity_ids", [entry.data.get("sensor_entity_id")]))
    aggregation = entry.data.get("aggregation_method", AGGREGATION_MIN)
    _LOGGER.info(
        "Report Temperature configured with %d sensor(s), %s aggregation, %d minute interval",
        sensor_count,
        aggregation,
        interval_minutes,
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok
