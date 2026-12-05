"""Setup, entities, reboot button and auth failure."""
from __future__ import annotations

from datetime import timedelta
from unittest.mock import AsyncMock

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.sagemcom_fast3896.api import SagemcomAuthError
from custom_components.sagemcom_fast3896.const import DOMAIN

from .conftest import make_poll

DATA = {CONF_HOST: "192.0.2.1", CONF_USERNAME: "admin", CONF_PASSWORD: "test-password"}


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, unique_id="test-serial-0001", data=DATA, title="Sagemcom F@st 3896")
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _eid(hass: HomeAssistant, platform: str, key: str) -> str:
    eid = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"test-serial-0001_{key}")
    assert eid, key
    return eid


async def test_setup_and_values(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.LOADED

    assert hass.states.get(_eid(hass, "binary_sensor", "cable_link")).state == "on"
    assert hass.states.get(_eid(hass, "sensor", "docsis_status")).state == "OPERATIONAL"
    assert hass.states.get(_eid(hass, "sensor", "snr_min")).state == "38.0"
    assert hass.states.get(_eid(hass, "sensor", "ds_locked")).state == "3"
    assert float(hass.states.get(_eid(hass, "sensor", "download_total")).state) == 1.0  # GB
    assert hass.states.get(_eid(hass, "sensor", "uncorrectable_total")).state == "5"
    assert hass.states.get(_eid(hass, "sensor", "online_since")).state not in ("unknown", "unavailable")

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_counters_survive_modem_reboot(
    hass: HomeAssistant, mock_client: AsyncMock, freezer: FrozenDateTimeFactory
) -> None:
    await _setup(hass)
    dl = _eid(hass, "sensor", "download_total")
    mock_client.async_poll.return_value = make_poll(download=3_000_000_000, uncorrectable=8)
    freezer.tick(timedelta(minutes=5))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert float(hass.states.get(dl).state) == 3.0

    # Reboot: the modem counters start again from a small value.
    mock_client.async_poll.return_value = make_poll(download=500_000_000, uncorrectable=1)
    freezer.tick(timedelta(minutes=5))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert float(hass.states.get(dl).state) == 3.5
    assert hass.states.get(_eid(hass, "sensor", "uncorrectable_total")).state == "9"


async def test_event_log_sensors(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    from homeassistant.util import dt as dt_util

    mock_client.async_poll.return_value = make_poll(log_date=dt_util.now().strftime("%d.%m.%Y"))
    await _setup(hass)
    state = hass.states.get(_eid(hass, "sensor", "failures_24h"))
    # Lines at 10:0x today; if the test runs before 10:00 they are "in the future" but still < 24 h
    assert state.state == "2"
    last = hass.states.get(_eid(hass, "sensor", "last_failure"))
    assert "MDD" in last.attributes["event"]


async def test_restart_button(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    await hass.services.async_call(
        "button", "press", {"entity_id": _eid(hass, "button", "restart")}, blocking=True
    )
    mock_client.async_reboot.assert_awaited_once()


async def test_auth_failure_starts_reauth(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    mock_client.async_poll.side_effect = SagemcomAuthError("XMO_AUTHENTICATION_ERR")
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert any(f["context"]["source"] == "reauth" for f in flows)
