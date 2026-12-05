"""Restart button of the Sagemcom F@st 3896."""
from __future__ import annotations

import logging

from homeassistant.components.button import (
    ButtonDeviceClass,
    ButtonEntity,
    ButtonEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import Fast3896ConfigEntry
from .api import SagemcomError
from .entity import Fast3896Entity

_LOGGER = logging.getLogger(__name__)

RESTART = ButtonEntityDescription(
    key="restart",
    device_class=ButtonDeviceClass.RESTART,
    entity_category=EntityCategory.CONFIG,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: Fast3896ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([Fast3896RestartButton(entry.runtime_data, RESTART)])


class Fast3896RestartButton(Fast3896Entity, ButtonEntity):
    """Software restart, the same as the Restart button of the modem's web page."""

    async def async_press(self) -> None:
        try:
            await self.coordinator.client.async_reboot()
        except SagemcomError as err:
            raise HomeAssistantError(f"The modem refused the restart: {err}") from err
        _LOGGER.warning("Restart requested for the modem at %s", self.coordinator.client.host)
