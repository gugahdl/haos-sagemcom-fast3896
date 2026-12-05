"""Sagemcom F@st 3896 (DOCSIS 3.1 cable modem) integration."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import aiohttp_client

from .api import Fast3896Client
from .const import PLATFORMS
from .coordinator import Fast3896Coordinator

type Fast3896ConfigEntry = ConfigEntry[Fast3896Coordinator]


async def async_setup_entry(hass: HomeAssistant, entry: Fast3896ConfigEntry) -> bool:
    """Set up the modem from a config entry."""
    client = Fast3896Client(
        aiohttp_client.async_get_clientsession(hass),
        entry.data[CONF_HOST],
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
    )
    coordinator = Fast3896Coordinator(hass, entry, client)
    await coordinator.async_load_state()
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: Fast3896ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_reload(hass: HomeAssistant, entry: Fast3896ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
