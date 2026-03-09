"""Switch platform for ISMA Modbus integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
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
    """Set up ISMA Modbus switches."""
    data = hass.data[DOMAIN][config_entry.entry_id]
    coordinator = data["coordinator"]
    client = data["client"]

    device_type = config_entry.data.get(CONF_DEVICE_TYPE, "isma_b_mg2")
    device_config = DEVICE_TYPES.get(device_type, DEVICE_TYPES["isma_b_mg2"])

    entities = []

    for i in range(device_config["digital_outputs"]):
        entities.append(
            ISMADigitalOutputSwitch(
                coordinator,
                config_entry,
                client,
                i,
                f"Digital Output {i + 1}",
            )
        )

    async_add_entities(entities)


class ISMADigitalOutputSwitch(CoordinatorEntity, SwitchEntity):
    """Representation of an ISMA digital output as a switch."""

    def __init__(self, coordinator, config_entry, client, output_number, name):
        """Initialize the switch."""
        super().__init__(coordinator)
        self._client = client
        self._output_number = output_number
        self._attr_name = f"{config_entry.data['host']} {name}"
        self._attr_unique_id = (
            f"{config_entry.entry_id}_digital_output_{output_number}"
        )

    @property
    def is_on(self) -> bool:
        """Return true if the switch is on."""
        if self.coordinator.data and "digital_outputs" in self.coordinator.data:
            outputs = self.coordinator.data["digital_outputs"]
            if self._output_number < len(outputs):
                return outputs[self._output_number]
        return False

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        await self.hass.async_add_executor_job(
            self._client.write_digital_output, self._output_number, True
        )
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self.hass.async_add_executor_job(
            self._client.write_digital_output, self._output_number, False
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
