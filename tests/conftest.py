"""Shared fixtures. The modem replies are synthetic (no real device data)."""
from __future__ import annotations

from collections.abc import Generator
from unittest.mock import AsyncMock, patch

import pytest

from custom_components.sagemcom_fast3896.const import DOMAIN

DEVICE_INFO = {
    "ModelName": "FAST3896",
    "Manufacturer": "Sagemcom",
    "ModelNumber": "FAST3896-00",
    "SerialNumber": "TEST-SERIAL-0001",
    "HardwareVersion": "1.0",
    "SoftwareVersion": "FAST3896_test_fw",
    "MACAddress": "00:00:5E:00:53:01",
}

EVENT_LOG = "\n".join(
    [
        "01.01.2013 00:01:06 INF DOCSIS 0 Cable Modem powered up",
        "{d} 10:00:00 INF GUI 0 Modem login was successful",
        "{d} 10:05:00 INF DOCSIS 0 Started Unicast Maintenance Ranging - No Response received - T3 time-out",
        "{d} 10:05:10 INF DOCSIS 0 CM-STATUS message sent. Event Type Code: 4; Chan ID: 32",
        "{d} 10:06:00 INF DOCSIS 0 MDD message timeout;CM-MAC=<mac>",
        "{d} 10:07:00 INF GUI 0 Modem logout was successful",
    ]
)


def make_poll(download: int = 1_000_000_000, upload: int = 100_000_000, uncorrectable: int = 5, log_date: str = "") -> dict:
    return {
        "Device/Docsis/CableModem/Status": "OPERATIONAL",
        "Device/Docsis/CableModem/ServerBootState": "OPERATIONAL",
        "Device/Docsis/CableModem/Downstreams": [
            {"ChannelID": 1, "LockStatus": True, "Frequency": 225000000.0, "SNR": 39.0, "PowerLevel": 9.6,
             "Modulation": "Qam256", "BandWidth": 6000000, "CorrectableCodewords": 10, "UncorrectableCodewords": uncorrectable},
            {"ChannelID": 2, "LockStatus": True, "Frequency": 231000000.0, "SNR": 40.5, "PowerLevel": 11.2,
             "Modulation": "Qam256", "BandWidth": 6000000, "CorrectableCodewords": 20, "UncorrectableCodewords": 0},
            {"ChannelID": 32, "LockStatus": True, "Frequency": 800000000.0, "SNR": 38.0, "PowerLevel": 2.0,
             "Modulation": "ofdm", "BandWidth": 142000000, "CorrectableCodewords": 9_999_999_999, "UncorrectableCodewords": 0},
        ],
        "Device/Docsis/CableModem/Upstreams": [
            {"ChannelID": 1, "LockStatus": True, "Frequency": 40000000.0, "PowerLevel": 45.0, "Modulation": "atdma"},
            {"ChannelID": 7, "LockStatus": True, "Frequency": 60000000.0, "PowerLevel": 110.0, "Modulation": "ofdma"},
        ],
        "Device/DeviceInfo/UpTime": 3600,
        "Device/DeviceInfo/RebootCount": 3,
        "Device/DeviceInfo/SoftwareVersion": "FAST3896_test_fw",
        "Device/WatchDog/LastRebootCause": "Soft",
        "Device/WatchDog/LastRebootSource": "GUI",
        "Device/DeviceInfo/MemoryStatus": {"Total": 1000, "Free": 700, "FreeMemoryPercentage": 70},
        "ethernet": [
            {"Alias": "PHY1", "Status": "DORMANT", "Stats": {"BytesSent": "0", "BytesReceived": "0"}},
            {"Alias": "PHY4", "Status": "UP", "Stats": {"BytesSent": str(download), "BytesReceived": str(upload)}},
            {"Alias": "PRIVBR0", "Status": "UP", "Stats": {"BytesSent": "999", "BytesReceived": "999"}},
        ],
        "event_log": EVENT_LOG.format(d=log_date) if log_date else None,
        "event_log_error": None,
    }


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def mock_client() -> Generator[AsyncMock]:
    """Patch the client everywhere it is created."""
    with (
        patch("custom_components.sagemcom_fast3896.Fast3896Client", autospec=True) as init_cls,
        patch("custom_components.sagemcom_fast3896.config_flow.Fast3896Client", new=init_cls),
    ):
        client = init_cls.return_value
        client.host = "192.0.2.1"
        client.async_get_device_info.return_value = DEVICE_INFO
        client.async_poll.return_value = make_poll()
        yield client


__all__ = ["DOMAIN", "DEVICE_INFO", "make_poll"]
