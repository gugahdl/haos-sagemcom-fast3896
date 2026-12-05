"""Binary sensors of the Sagemcom F@st 3896."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import Fast3896ConfigEntry
from .const import OPERATIONAL_STATES
from .entity import Fast3896Entity

CABLE_LINK = BinarySensorEntityDescription(
    key="cable_link",
    translation_key="cable_link",
    device_class=BinarySensorDeviceClass.CONNECTIVITY,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: Fast3896ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([Fast3896CableLink(entry.runtime_data, CABLE_LINK)])


class Fast3896CableLink(Fast3896Entity, BinarySensorEntity):
    """On while the DOCSIS link to the operator is operational."""

    @property
    def is_on(self) -> bool | None:
        status = (self.coordinator.data or {}).get("status")
        if status is None:
            return None
        return str(status).upper() in OPERATIONAL_STATES
