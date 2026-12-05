"""Diagnostics download for the Sagemcom F@st 3896."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant

from . import Fast3896ConfigEntry

TO_REDACT = {CONF_HOST, CONF_PASSWORD, CONF_USERNAME, "unique_id"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: Fast3896ConfigEntry
) -> dict[str, Any]:
    data = dict(entry.runtime_data.data or {})
    # The event log can mention addresses of the operator network: leave it out.
    data.pop("log_tail", None)
    data.pop("last_failure", None)
    return {
        "entry": async_redact_data(
            {"data": dict(entry.data), "options": dict(entry.options), "unique_id": entry.unique_id},
            TO_REDACT,
        ),
        "data": data,
    }
