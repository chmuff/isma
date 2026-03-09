"""Constants for the ISMA Modbus integration."""

DOMAIN = "isma_modbus"

DEFAULT_PORT = 502
DEFAULT_SCAN_INTERVAL = 5

CONF_DEVICE_TYPE = "device_type"
CONF_SLAVE_ID = "slave_id"

DEFAULT_SLAVE_ID = 1

DEVICE_TYPES = {
    "isma_b_mg2": {
        "name": "ISMA-B-MG2",
        "digital_inputs": 8,
        "digital_outputs": 8,
        "analog_inputs": 4,
        "analog_outputs": 2,
    },
    "isma_b_aac20": {
        "name": "ISMA-B-AAC20",
        "digital_inputs": 8,
        "digital_outputs": 4,
        "analog_inputs": 6,
        "analog_outputs": 4,
    },
    "isma_b_fcu": {
        "name": "ISMA-B-FCU",
        "digital_inputs": 6,
        "digital_outputs": 6,
        "analog_inputs": 4,
        "analog_outputs": 2,
    },
    "isma_b_mg": {
        "name": "ISMA-B-MG",
        "digital_inputs": 6,
        "digital_outputs": 6,
        "analog_inputs": 2,
        "analog_outputs": 2,
    },
}

DIGITAL_INPUT_START = 0
DIGITAL_OUTPUT_START = 100
ANALOG_INPUT_START = 200
ANALOG_OUTPUT_START = 300

ATTR_DIGITAL_INPUTS = "digital_inputs"
ATTR_DIGITAL_OUTPUTS = "digital_outputs"
ATTR_ANALOG_INPUTS = "analog_inputs"
ATTR_ANALOG_OUTPUTS = "analog_outputs"
