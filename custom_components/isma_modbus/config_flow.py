"""Config flow for ISMA Modbus integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import config_validation as cv

from .const import (
    DOMAIN,
    DEFAULT_PORT,
    DEFAULT_SLAVE_ID,
    CONF_SLAVE_ID,
    CONF_DEVICE_TYPE,
    DEVICE_TYPES,
)
from .isma_client import ISMAModbusClient

_LOGGER = logging.getLogger(__name__)


class ISMAModbusConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for ISMA Modbus."""

    VERSION = 1

    def __init__(self):
        """Initialize the config flow."""
        self._discovered_devices = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        return self.async_show_menu(
            step_id="user",
            menu_options=["manual", "discovery"],
        )

    async def async_step_manual(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle manual configuration."""
        errors = {}

        if user_input is not None:
            host = user_input[CONF_HOST]
            port = user_input.get(CONF_PORT, DEFAULT_PORT)
            slave_id = user_input.get(CONF_SLAVE_ID, DEFAULT_SLAVE_ID)

            try:
                client = ISMAModbusClient(host, port, slave_id)
                if await self.hass.async_add_executor_job(client.connect):
                    await self.hass.async_add_executor_job(client.disconnect)

                    await self.async_set_unique_id(f"{host}_{port}_{slave_id}")
                    self._abort_if_unique_id_configured()

                    return self.async_create_entry(
                        title=user_input.get(CONF_NAME, f"ISMA Module {host}"),
                        data={
                            CONF_HOST: host,
                            CONF_PORT: port,
                            CONF_SLAVE_ID: slave_id,
                            CONF_DEVICE_TYPE: user_input.get(CONF_DEVICE_TYPE, "isma_b_mg2"),
                        },
                    )
                else:
                    errors["base"] = "cannot_connect"
            except Exception as err:
                _LOGGER.exception("Unexpected exception: %s", err)
                errors["base"] = "unknown"

        data_schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Optional(CONF_PORT, default=DEFAULT_PORT): cv.port,
                vol.Optional(CONF_SLAVE_ID, default=DEFAULT_SLAVE_ID): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=247)
                ),
                vol.Optional(CONF_NAME): str,
                vol.Optional(CONF_DEVICE_TYPE, default="isma_b_mg2"): vol.In(
                    {k: v["name"] for k, v in DEVICE_TYPES.items()}
                ),
            }
        )

        return self.async_show_form(
            step_id="manual", data_schema=data_schema, errors=errors
        )

    async def async_step_discovery(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle discovery of ISMA devices."""
        if user_input is not None:
            selected = user_input["device"]
            device = next(d for d in self._discovered_devices if d["host"] == selected)

            await self.async_set_unique_id(f"{device['host']}_{device['port']}_1")
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=device["name"],
                data={
                    CONF_HOST: device["host"],
                    CONF_PORT: device["port"],
                    CONF_SLAVE_ID: DEFAULT_SLAVE_ID,
                    CONF_DEVICE_TYPE: "isma_b_mg2",
                },
            )

        if not self._discovered_devices:
            self._discovered_devices = await ISMAModbusClient.discover_devices()

        if not self._discovered_devices:
            return self.async_abort(reason="no_devices_found")

        device_options = {d["host"]: d["name"] for d in self._discovered_devices}

        return self.async_show_form(
            step_id="discovery",
            data_schema=vol.Schema(
                {
                    vol.Required("device"): vol.In(device_options),
                }
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> ISMAModbusOptionsFlowHandler:
        """Get the options flow for this handler."""
        return ISMAModbusOptionsFlowHandler(config_entry)


class ISMAModbusOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for ISMA Modbus."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_DEVICE_TYPE,
                        default=self.config_entry.data.get(
                            CONF_DEVICE_TYPE, "isma_b_mg2"
                        ),
                    ): vol.In({k: v["name"] for k, v in DEVICE_TYPES.items()}),
                }
            ),
        )
