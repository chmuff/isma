"""Climate platform for ISMA Modbus integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature, ATTR_TEMPERATURE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ISMA Modbus climate entities."""
    data = hass.data[DOMAIN][config_entry.entry_id]
    coordinator = data["coordinator"]
    client = data["client"]

    entities = [
        ISMAClimate(coordinator, config_entry, client, "Climate Controller")
    ]

    async_add_entities(entities)


class ISMAClimate(CoordinatorEntity, ClimateEntity):
    """Representation of an ISMA climate controller."""

    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.FAN_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT, HVACMode.COOL, HVACMode.AUTO]
    _attr_fan_modes = ["auto", "low", "medium", "high"]

    def __init__(self, coordinator, config_entry, client, name):
        """Initialize the climate entity."""
        super().__init__(coordinator)
        self._client = client
        self._attr_name = f"{config_entry.data['host']} {name}"
        self._attr_unique_id = f"{config_entry.entry_id}_climate"
        self._attr_min_temp = 10.0
        self._attr_max_temp = 30.0
        self._attr_target_temperature_step = 0.5

    @property
    def current_temperature(self) -> float | None:
        """Return the current temperature."""
        if self.coordinator.data and "analog_inputs" in self.coordinator.data:
            inputs = self.coordinator.data["analog_inputs"]
            if len(inputs) > 0:
                return inputs[0]
        return None

    @property
    def target_temperature(self) -> float | None:
        """Return the temperature we try to reach."""
        if self.coordinator.data and "analog_outputs" in self.coordinator.data:
            outputs = self.coordinator.data["analog_outputs"]
            if len(outputs) > 0:
                return outputs[0]
        return 20.0

    @property
    def hvac_mode(self) -> HVACMode:
        """Return current operation mode."""
        if self.coordinator.data and "digital_outputs" in self.coordinator.data:
            outputs = self.coordinator.data["digital_outputs"]
            if len(outputs) > 0 and outputs[0]:
                return HVACMode.HEAT
        return HVACMode.OFF

    @property
    def fan_mode(self) -> str | None:
        """Return the fan setting."""
        return "auto"

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set new target temperature."""
        if (temperature := kwargs.get(ATTR_TEMPERATURE)) is None:
            return

        await self.hass.async_add_executor_job(
            self._client.write_analog_output, 0, temperature
        )
        await self.coordinator.async_request_refresh()

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set new target hvac mode."""
        if hvac_mode == HVACMode.OFF:
            await self.hass.async_add_executor_job(
                self._client.write_digital_output, 0, False
            )
        elif hvac_mode in (HVACMode.HEAT, HVACMode.COOL, HVACMode.AUTO):
            await self.hass.async_add_executor_job(
                self._client.write_digital_output, 0, True
            )
        await self.coordinator.async_request_refresh()

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        """Set new target fan mode."""
        _LOGGER.info("Setting fan mode to %s", fan_mode)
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
