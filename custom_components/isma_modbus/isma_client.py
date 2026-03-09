"""ISMA Modbus TCP Client."""
from __future__ import annotations

import logging
from typing import Any

from pymodbus.client import ModbusTcpClient
from pymodbus.exceptions import ModbusException

_LOGGER = logging.getLogger(__name__)


class ISMAModbusClient:
    """Client for ISMA Modbus TCP communication."""

    def __init__(self, host: str, port: int = 502, slave_id: int = 1):
        """Initialize the ISMA Modbus client."""
        self.host = host
        self.port = port
        self.slave_id = slave_id
        self._client = ModbusTcpClient(host, port=port, timeout=5)
        self._device_info = {}

    def connect(self) -> bool:
        """Connect to the ISMA module."""
        try:
            result = self._client.connect()
            if result:
                _LOGGER.info("Connected to ISMA module at %s:%s", self.host, self.port)
                self._detect_device_type()
            return result
        except Exception as err:
            _LOGGER.error("Connection failed: %s", err)
            return False

    def disconnect(self):
        """Disconnect from the ISMA module."""
        if self._client:
            self._client.close()
            _LOGGER.info("Disconnected from ISMA module at %s:%s", self.host, self.port)

    def _detect_device_type(self):
        """Detect the ISMA device type."""
        try:
            result = self._client.read_holding_registers(0, 10, slave=self.slave_id)
            if not result.isError():
                device_id = result.registers[0] if result.registers else 0
                _LOGGER.info("Detected ISMA device ID: %s", device_id)
                self._device_info["device_id"] = device_id
        except Exception as err:
            _LOGGER.warning("Could not detect device type: %s", err)

    def read_digital_inputs(self, count: int = 8) -> list[bool]:
        """Read digital inputs."""
        try:
            result = self._client.read_discrete_inputs(0, count, slave=self.slave_id)
            if not result.isError():
                return result.bits[:count]
            _LOGGER.error("Error reading digital inputs: %s", result)
            return [False] * count
        except Exception as err:
            _LOGGER.error("Exception reading digital inputs: %s", err)
            return [False] * count

    def read_digital_outputs(self, count: int = 8) -> list[bool]:
        """Read digital outputs."""
        try:
            result = self._client.read_coils(0, count, slave=self.slave_id)
            if not result.isError():
                return result.bits[:count]
            _LOGGER.error("Error reading digital outputs: %s", result)
            return [False] * count
        except Exception as err:
            _LOGGER.error("Exception reading digital outputs: %s", err)
            return [False] * count

    def write_digital_output(self, output: int, value: bool) -> bool:
        """Write a digital output."""
        try:
            result = self._client.write_coil(output, value, slave=self.slave_id)
            if not result.isError():
                _LOGGER.debug("Wrote digital output %s: %s", output, value)
                return True
            _LOGGER.error("Error writing digital output: %s", result)
            return False
        except Exception as err:
            _LOGGER.error("Exception writing digital output: %s", err)
            return False

    def read_analog_inputs(self, count: int = 4) -> list[float]:
        """Read analog inputs (in holding registers)."""
        try:
            result = self._client.read_input_registers(0, count, slave=self.slave_id)
            if not result.isError():
                return [self._convert_register_to_float(reg) for reg in result.registers[:count]]
            _LOGGER.error("Error reading analog inputs: %s", result)
            return [0.0] * count
        except Exception as err:
            _LOGGER.error("Exception reading analog inputs: %s", err)
            return [0.0] * count

    def read_analog_outputs(self, count: int = 2) -> list[float]:
        """Read analog outputs."""
        try:
            result = self._client.read_holding_registers(100, count, slave=self.slave_id)
            if not result.isError():
                return [self._convert_register_to_float(reg) for reg in result.registers[:count]]
            _LOGGER.error("Error reading analog outputs: %s", result)
            return [0.0] * count
        except Exception as err:
            _LOGGER.error("Exception reading analog outputs: %s", err)
            return [0.0] * count

    def write_analog_output(self, output: int, value: float) -> bool:
        """Write an analog output."""
        try:
            register_value = self._convert_float_to_register(value)
            result = self._client.write_register(100 + output, register_value, slave=self.slave_id)
            if not result.isError():
                _LOGGER.debug("Wrote analog output %s: %s", output, value)
                return True
            _LOGGER.error("Error writing analog output: %s", result)
            return False
        except Exception as err:
            _LOGGER.error("Exception writing analog output: %s", err)
            return False

    def read_all_data(self) -> dict[str, Any]:
        """Read all data from the ISMA module."""
        return {
            "digital_inputs": self.read_digital_inputs(8),
            "digital_outputs": self.read_digital_outputs(8),
            "analog_inputs": self.read_analog_inputs(6),
            "analog_outputs": self.read_analog_outputs(4),
            "device_info": self._device_info,
        }

    @staticmethod
    def _convert_register_to_float(register: int) -> float:
        """Convert a Modbus register to a float value."""
        if register > 32767:
            register = register - 65536
        return register / 10.0

    @staticmethod
    def _convert_float_to_register(value: float) -> int:
        """Convert a float value to a Modbus register."""
        register = int(value * 10)
        if register < 0:
            register = 65536 + register
        return register

    @staticmethod
    async def discover_devices(network: str = "192.168.1") -> list[dict[str, Any]]:
        """Discover ISMA devices on the network."""
        import asyncio

        devices = []

        async def check_host(ip: str):
            """Check if a host is an ISMA device."""
            try:
                client = ModbusTcpClient(ip, port=502, timeout=2)
                if client.connect():
                    try:
                        result = client.read_holding_registers(0, 1, slave=1)
                        if not result.isError():
                            devices.append({
                                "host": ip,
                                "port": 502,
                                "name": f"ISMA Module ({ip})",
                            })
                    finally:
                        client.close()
            except Exception:
                pass

        tasks = [check_host(f"{network}.{i}") for i in range(1, 255)]
        await asyncio.gather(*tasks)

        return devices
