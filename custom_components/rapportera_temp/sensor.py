"""Sensor platform for Report Temperature."""
import logging

from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, DEFAULT_VIA

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    async_add_entities(
        [
            RapporteraTempStatusSensor(hass, config_entry),
            RapporteraTempTemperatureSensor(hass, config_entry),
        ],
        True,
    )


class RapporteraTempStatusSensor(SensorEntity):
    """Representation of a Report Temperature Status sensor."""

    def __init__(self, hass: HomeAssistant, config_entry: ConfigEntry) -> None:
        """Initialize the sensor."""
        self._hass = hass
        self._config_entry = config_entry
        sensors = config_entry.data.get(
            "sensor_entity_ids", [config_entry.data.get("sensor_entity_id")]
        )
        if not isinstance(sensors, list):
            sensors = [sensors]
        sensor_count = len([s for s in sensors if s])
        default_name = f"Report Temperature ({sensor_count} sensor{'s' if sensor_count > 1 else ''})"
        entity_name = config_entry.data.get("entity_name", default_name)
        self._attr_name = f"{entity_name} Status"
        self._attr_unique_id = f"{DOMAIN}_{config_entry.entry_id}_status"
        self._attr_icon = "mdi:cloud-upload"
        self._attr_should_poll = True

    @property
    def state(self):
        """Return the state of the sensor."""
        data = self._hass.data.get(DOMAIN, {}).get(self._config_entry.entry_id, {})
        return data.get("last_update_status", "pending")

    @property
    def extra_state_attributes(self):
        """Return the state attributes."""
        data = self._hass.data.get(DOMAIN, {}).get(self._config_entry.entry_id, {})
        config = data.get("config", self._config_entry.data)

        sensors = config.get("sensor_entity_ids", [config.get("sensor_entity_id")])
        if not isinstance(sensors, list):
            sensors = [sensors]

        return {
            "sensors": sensors,
            "sensor_count": len([s for s in sensors if s]),
            "aggregation_method": config.get("aggregation_method", "min"),
            "active_sensor": data.get("active_sensor"),
            "sensor_temperatures": data.get("sensor_temperatures", {}),
            "sensor_power_config": config.get("sensor_power_config", {}),
            "last_reported_battery": data.get("last_reported_battery"),
            "via": DEFAULT_VIA,
            "hash_code": (config.get("hash_code", "")[:8] + "...") if config.get("hash_code") else "N/A",
            "interval_minutes": config.get("interval", 5),
            "last_update_status": data.get("last_update_status", "pending"),
            "last_update_message": data.get("last_update_message", "No updates yet"),
            "last_update_time": data.get("last_update_time"),
            "last_reported_temperature": data.get("last_reported_temperature"),
        }

    @property
    def icon(self):
        """Return the icon based on status."""
        data = self._hass.data.get(DOMAIN, {}).get(self._config_entry.entry_id, {})
        status = data.get("last_update_status", "pending")

        if status == "success":
            return "mdi:cloud-check"
        if status == "failed":
            return "mdi:cloud-alert"
        return "mdi:cloud-upload"


class RapporteraTempTemperatureSensor(SensorEntity):
    """Representation of the aggregated temperature sensor."""

    def __init__(self, hass: HomeAssistant, config_entry: ConfigEntry) -> None:
        """Initialize the sensor."""
        self._hass = hass
        self._config_entry = config_entry
        entity_name = config_entry.data.get("entity_name", "Report Temperature")
        self._attr_name = f"{entity_name} Temperature"
        self._attr_unique_id = f"{DOMAIN}_{config_entry.entry_id}_temperature"
        self._attr_device_class = SensorDeviceClass.TEMPERATURE
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
        self._attr_should_poll = True
        self._attr_icon = "mdi:thermometer"

    @property
    def native_value(self):
        """Return the temperature value."""
        data = self._hass.data.get(DOMAIN, {}).get(self._config_entry.entry_id, {})
        return data.get("last_temperature")

    @property
    def extra_state_attributes(self):
        """Return the state attributes."""
        data = self._hass.data.get(DOMAIN, {}).get(self._config_entry.entry_id, {})
        config = data.get("config", self._config_entry.data)

        sensors = config.get("sensor_entity_ids", [config.get("sensor_entity_id")])
        if not isinstance(sensors, list):
            sensors = [sensors]

        return {
            "aggregation_method": config.get("aggregation_method", "min"),
            "active_sensor": data.get("active_sensor"),
            "source_sensors": sensors,
            "sensor_count": len([s for s in sensors if s]),
            "sensor_temperatures": data.get("sensor_temperatures", {}),
            "last_reported_temperature": data.get("last_reported_temperature"),
            "last_reported_battery": data.get("last_reported_battery"),
        }

    @property
    def available(self):
        """Return if the sensor is available."""
        data = self._hass.data.get(DOMAIN, {}).get(self._config_entry.entry_id, {})
        return data.get("last_temperature") is not None
