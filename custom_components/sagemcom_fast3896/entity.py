"""Base entity for the Sagemcom F@st 3896."""
from __future__ import annotations

from homeassistant.const import CONF_HOST
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DEFAULT_NAME, DOMAIN, MANUFACTURER
from .coordinator import Fast3896Coordinator


class Fast3896Entity(CoordinatorEntity[Fast3896Coordinator]):
    """Entity attached to the modem device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: Fast3896Coordinator, description: EntityDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
            manufacturer=MANUFACTURER,
            model="F@st 3896",
            name=DEFAULT_NAME,
            sw_version=(coordinator.data or {}).get("software_version"),
            configuration_url=f"http://{entry.data[CONF_HOST]}",
        )
