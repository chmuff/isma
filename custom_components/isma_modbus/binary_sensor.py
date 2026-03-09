"""Binary sensor platform for ISMA Modbus integration."""
from __future__ import annotations

import logging

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorDeviceClass,
)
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
    """Set up ISMA Modbus binary sensors."""
    data = hass.data[DOMAIN][config_entry.entry_id]
    coordinator = data["coordinator"]
    client = data["client"]

    device_type = config_entry.data.get(CONF_DEVICE_TYPE, "isma_b_mg2")
    device_config = DEVICE_TYPES.get(device_type, DEVICE_TYPES["isma_b_mg2"])

    entities = []

    for i in range(device_config["digital_inputs"]):
        entities.append(
            ISMADigitalInputSensor(
                coordinator,
                config_entry,
                client,
                i,
                f"Digital Input {i + 1}",
            )
        )

    async_add_entities(entities)


class ISMADigitalInputSensor(CoordinatorEntity, BinarySensorEntity):
    """Representation of an ISMA digital input as a binary sensor."""

    def __init__(self, coordinator, config_entry, client, input_number, name):
        """Initialize the binary sensor."""
        super().__init__(coordinator)
        self._client = client
        self._input_number = input_number
        self._attr_name = f"{config_entry.data['host']} {name}"
        self._attr_unique_id = (
            f"{config_entry.entry_id}_digital_input_{input_number}"
        )
        self._attr_device_class = BinarySensorDeviceClass.OPENING

    @property
    def is_on(self) -> bool:
        """Return true if the binary sensor is on."""
        if self.coordinator.data and "digital_inputs" in self.coordinator.data:
            inputs = self.coordinator.data["digital_inputs"]
            if self._input_number < len(inputs):
                return inputs[self._input_number]
        return False

    @property
    def device_info(self):
        """Return device information."""
        return {
            "identifiers": {(DOMAIN, self.coordinator.config_entry.entry_id)},
            "name": f"ISMA Module {self._client.host}",
            "manufacturer": "ISMA",
            "model": "Modbus TCP Module",
        }
