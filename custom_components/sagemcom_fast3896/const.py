"""Constants for the Sagemcom F@st 3896 integration."""
from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "sagemcom_fast3896"
MANUFACTURER = "Sagemcom"
DEFAULT_NAME = "Sagemcom F@st 3896"

DEFAULT_HOST = "192.168.100.1"
DEFAULT_USERNAME = "admin"

CONF_SCAN_INTERVAL = "scan_interval"
CONF_EVENT_LOG = "read_event_log"
DEFAULT_SCAN_INTERVAL = 300  # seconds
MIN_SCAN_INTERVAL = 60
MAX_SCAN_INTERVAL = 3600
DEFAULT_EVENT_LOG = True

STORAGE_VERSION = 1

# Values of Device/Docsis/CableModem/Status that mean the cable link is up.
OPERATIONAL_STATES = {"OPERATIONAL", "11"}

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.BUTTON, Platform.SENSOR]
