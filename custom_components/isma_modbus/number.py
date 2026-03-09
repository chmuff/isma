"""Number platform for ISMA Modbus integration."""
from __future__ import annotations

import logging

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, CONF_DEVICE_TYPE, DEVICE_TYPES

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ISMA Modbus number entities."""
    data = hass.data[DOMAIN][config_entry.entry_id]
    coordinator = data["coordinator"]
    client = data["client"]

    device_type = config_entry.data.get(CONF_DEVICE_TYPE, "isma_b_mg2")
    device_config = DEVICE_TYPES.get(device_type, DEVICE_TYPES["isma_b_mg2"])

    entities = []

    for i in range(device_config["analog_outputs"]):
        entities.append(
            ISMAAnalogOutputNumber(
                coordinator,
                config_entry,
                client,
                i,
                f"Analog Output {i + 1}",
            )
        )

    async_add_entities(entities)


class ISMAAnalogOutputNumber(CoordinatorEntity, NumberEntity):
    """Representation of an ISMA analog output as a number entity."""

    _attr_mode = NumberMode.BOX
    _attr_native_min_value = 0.0
    _attr_native_max_value = 100.0
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator, config_entry, client, output_number, name):
        """Initialize the number entity."""
        super().__init__(coordinator)
        self._client = client
        self._output_number = output_number
        self._attr_name = f"{config_entry.data['host']} {name}"
        self._attr_unique_id = f"{config_entry.entry_id}_analog_output_{output_number}"

    @property
    def native_value(self) -> float | None:
        """Return the current value."""
        if self.coordinator.data and "analog_outputs" in self.coordinator.data:
            outputs = self.coordinator.data["analog_outputs"]
            if self._output_number < len(outputs):
                return outputs[self._output_number]
        return None

    async def async_set_native_value(self, value: float) -> None:
        """Set new value."""
        await self.hass.async_add_executor_job(
            self._client.write_analog_output, self._output_number, value
        )
        await self.coordinator.async_request_refresh()

    @property
    def device_info(self):
        """Return device information."""
        return {
            "identifiers": {(DOMAIN, self.coordinator.config_entry.entry_id)},
            "name": f"ISMA Module {self._client.host}",
            "manufacturer": "ISMA",
            "model": "Modbus TCP Module",
        }
