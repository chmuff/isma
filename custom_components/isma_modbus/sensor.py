"""Sensor platform for ISMA Modbus integration."""
from __future__ import annotations

import logging

from homeassistant.components.sensor import (
    SensorEntity,
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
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
    """Set up ISMA Modbus sensors."""
    data = hass.data[DOMAIN][config_entry.entry_id]
    coordinator = data["coordinator"]
    client = data["client"]

    device_type = config_entry.data.get(CONF_DEVICE_TYPE, "isma_b_mg2")
    device_config = DEVICE_TYPES.get(device_type, DEVICE_TYPES["isma_b_mg2"])

    entities = []

    for i in range(device_config["analog_inputs"]):
        entities.append(
            ISMAAnalogInputSensor(
                coordinator,
                config_entry,
                client,
                i,
                f"Analog Input {i + 1}",
            )
        )

    async_add_entities(entities)


class ISMAAnalogInputSensor(CoordinatorEntity, SensorEntity):
    """Representation of an ISMA analog input as a sensor."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, config_entry, client, input_number, name):
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._client = client
        self._input_number = input_number
        self._attr_name = f"{config_entry.data['host']} {name}"
        self._attr_unique_id = f"{config_entry.entry_id}_analog_input_{input_number}"

    @property
    def native_value(self) -> float | None:
        """Return the state of the sensor."""
        if self.coordinator.data and "analog_inputs" in self.coordinator.data:
            inputs = self.coordinator.data["analog_inputs"]
            if self._input_number < len(inputs):
                return inputs[self._input_number]
        return None

    @property
    def device_info(self):
        """Return device information."""
        return {
            "identifiers": {(DOMAIN, self.coordinator.config_entry.entry_id)},
            "name": f"ISMA Module {self._client.host}",
            "manufacturer": "ISMA",
            "model": "Modbus TCP Module",
        }
