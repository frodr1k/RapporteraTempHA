"""Config flow for Report Temperature integration."""
import logging
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    DOMAIN,
    AGGREGATION_MIN,
    AGGREGATION_MEAN,
    POWER_SOURCE_NONE,
    POWER_SOURCE_BATTERY,
    POWER_SOURCE_MAINS,
    POWER_SOURCE_VOLTAGE,
)

_LOGGER = logging.getLogger(__name__)

POWER_SOURCE_OPTIONS = [
    {"value": POWER_SOURCE_NONE, "label": "Ingen (skicka inte)"},
    {"value": POWER_SOURCE_BATTERY, "label": "Batterisensor (%)"},
    {"value": POWER_SOURCE_MAINS, "label": "Nätdriven (nat)"},
    {"value": POWER_SOURCE_VOLTAGE, "label": "Spänningssensor (V)"},
]


def _build_power_schema(sensor_ids: list[str], existing_config: dict) -> vol.Schema:
    """Build dynamic schema for per-sensor power/battery configuration."""
    schema_dict = {}
    for sensor_id in sensor_ids:
        current = existing_config.get(sensor_id, {})
        current_source = current.get("power_source", POWER_SOURCE_NONE)
        current_battery = current.get("battery_sensor_entity_id")

        schema_dict[
            vol.Optional(f"Strömkälla ({sensor_id})", default=current_source)
        ] = SelectSelector(
            SelectSelectorConfig(
                options=POWER_SOURCE_OPTIONS,
                mode=SelectSelectorMode.DROPDOWN,
            )
        )

        if current_battery:
            schema_dict[
                vol.Optional(f"Batteri/spänning ({sensor_id})", default=current_battery)
            ] = EntitySelector(EntitySelectorConfig(domain="sensor", multiple=False))
        else:
            schema_dict[
                vol.Optional(f"Batteri/spänning ({sensor_id})")
            ] = EntitySelector(EntitySelectorConfig(domain="sensor", multiple=False))

    return vol.Schema(schema_dict)


def _parse_power_input(sensor_ids: list[str], user_input: dict) -> dict:
    """Convert form input back into sensor_power_config dict."""
    power_config = {}
    for sensor_id in sensor_ids:
        power_config[sensor_id] = {
            "power_source": user_input.get(f"Strömkälla ({sensor_id})", POWER_SOURCE_NONE),
            "battery_sensor_entity_id": user_input.get(f"Batteri/spänning ({sensor_id})"),
        }
    return power_config


class RapporteraTempConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Report Temperature."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize config flow."""
        self._user_input: dict = {}

    async def async_step_user(self, user_input=None):
        """Step 1: Select sensors and basic settings."""
        errors = {}

        if user_input is not None:
            if not user_input.get("hash_code"):
                errors["hash_code"] = "missing_hash"
            elif not user_input.get("sensor_entity_ids"):
                errors["sensor_entity_ids"] = "missing_sensor"
            else:
                sensors = user_input["sensor_entity_ids"]
                if not isinstance(sensors, list):
                    sensors = [sensors]
                user_input["sensor_entity_ids"] = sensors[:3]

                if "aggregation_method" not in user_input:
                    user_input["aggregation_method"] = AGGREGATION_MIN

                if not user_input.get("entity_name"):
                    sensor_count = len(user_input["sensor_entity_ids"])
                    user_input["entity_name"] = (
                        f"Report Temperature ({sensor_count} sensor{'s' if sensor_count > 1 else ''})"
                    )

                self._user_input = user_input
                return await self.async_step_power()

        data_schema = vol.Schema(
            {
                vol.Required("hash_code"): str,
                vol.Required("sensor_entity_ids"): EntitySelector(
                    EntitySelectorConfig(domain="sensor", multiple=True)
                ),
                vol.Required("aggregation_method", default=AGGREGATION_MIN): SelectSelector(
                    SelectSelectorConfig(
                        options=[
                            {"value": AGGREGATION_MIN, "label": "Lägsta värdet (rekommenderat för skugga)"},
                            {"value": AGGREGATION_MEAN, "label": "Medelvärde"},
                        ],
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional("entity_name", default=""): str,
                vol.Optional("interval", default=5): NumberSelector(
                    NumberSelectorConfig(
                        min=1,
                        max=60,
                        step=1,
                        unit_of_measurement="minutes",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "hash_info": "Get your hash code from Temperatur.nu",
                "aggregation_info": "Lägsta värdet garanterar nästan alltid skugga",
            },
        )

    async def async_step_power(self, user_input=None):
        """Step 2: Configure power source / battery sensor per temperature sensor."""
        sensor_ids = self._user_input["sensor_entity_ids"]

        if user_input is not None:
            self._user_input["sensor_power_config"] = _parse_power_input(sensor_ids, user_input)
            return self.async_create_entry(
                title=self._user_input["entity_name"],
                data=self._user_input,
            )

        return self.async_show_form(
            step_id="power",
            data_schema=_build_power_schema(sensor_ids, {}),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow for this handler."""
        return RapporteraTempOptionsFlowHandler(config_entry)


class RapporteraTempOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for Report Temperature."""

    def __init__(self, config_entry):
        """Initialize options flow."""
        self._config_entry = config_entry
        self._user_input: dict = {}

    async def async_step_init(self, user_input=None):
        """Step 1: Update sensors and basic settings."""
        if user_input is not None:
            if "sensor_entity_ids" in user_input:
                sensors = user_input["sensor_entity_ids"]
                if not isinstance(sensors, list):
                    sensors = [sensors]
                user_input["sensor_entity_ids"] = sensors[:3]

            if not user_input.get("entity_name"):
                sensor_count = len(user_input.get("sensor_entity_ids", []))
                user_input["entity_name"] = (
                    f"Report Temperature ({sensor_count} sensor{'s' if sensor_count > 1 else ''})"
                )

            self._user_input = user_input
            return await self.async_step_power()

        current_sensors = self._config_entry.data.get(
            "sensor_entity_ids",
            [self._config_entry.data.get("sensor_entity_id", "")],
        )
        if not isinstance(current_sensors, list):
            current_sensors = [current_sensors] if current_sensors else []

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        "hash_code",
                        default=self._config_entry.data.get("hash_code", ""),
                    ): str,
                    vol.Required(
                        "sensor_entity_ids",
                        default=current_sensors,
                    ): EntitySelector(
                        EntitySelectorConfig(domain="sensor", multiple=True)
                    ),
                    vol.Required(
                        "aggregation_method",
                        default=self._config_entry.data.get("aggregation_method", AGGREGATION_MIN),
                    ): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                {"value": AGGREGATION_MIN, "label": "Lägsta värdet (rekommenderat för skugga)"},
                                {"value": AGGREGATION_MEAN, "label": "Medelvärde"},
                            ],
                            mode=SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    vol.Optional(
                        "entity_name",
                        default=self._config_entry.data.get("entity_name", ""),
                    ): str,
                    vol.Optional(
                        "interval",
                        default=self._config_entry.data.get("interval", 5),
                    ): int,
                }
            ),
            description_placeholders={
                "aggregation_info": "Lägsta värdet garanterar nästan alltid skugga"
            },
        )

    async def async_step_power(self, user_input=None):
        """Step 2: Update per-sensor power/battery settings."""
        sensor_ids = self._user_input["sensor_entity_ids"]
        existing_power = self._config_entry.data.get("sensor_power_config", {})

        if user_input is not None:
            self._user_input["sensor_power_config"] = _parse_power_input(sensor_ids, user_input)
            self.hass.config_entries.async_update_entry(
                self._config_entry,
                data={**self._config_entry.data, **self._user_input},
                title=self._user_input["entity_name"],
            )
            return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="power",
            data_schema=_build_power_schema(sensor_ids, existing_power),
        )
