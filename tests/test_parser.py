"""Parser tests (pure functions)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from custom_components.sagemcom_fast3896.parser import (
    accumulate,
    ethernet_totals,
    is_failure,
    memory_used_percent,
    parse_event_log,
    summarize_docsis,
)

from .conftest import make_poll

TZ = timezone(timedelta(hours=-3))


def test_summarize_excludes_ofdm_from_power_and_corrected() -> None:
    d = summarize_docsis(make_poll())
    assert d["status"] == "OPERATIONAL"
    assert (d["ds_channels"], d["ds_locked"], d["us_channels"], d["us_locked"]) == (3, 3, 2, 2)
    assert d["snr_min"] == 38.0
    assert (d["ds_power_min"], d["ds_power_max"]) == (9.6, 11.2)
    assert (d["us_power_min"], d["us_power_max"]) == (45.0, 45.0)  # OFDMA 110 ignored
    assert d["corrected"] == 30  # OFDM billions ignored
    assert d["uncorrectable"] == 5


def test_summarize_handles_missing_data() -> None:
    d = summarize_docsis({})
    assert d["ds_channels"] == 0
    assert d["snr_min"] is None
    assert d["uncorrectable"] is None


def test_ethernet_totals_sums_phy_ports_only() -> None:
    assert ethernet_totals(make_poll(download=10, upload=3)["ethernet"]) == (10, 3)
    assert ethernet_totals({"Interfaces": make_poll(download=10, upload=3)["ethernet"]}) == (10, 3)
    assert ethernet_totals(None) is None


def test_memory_used() -> None:
    assert memory_used_percent({"FreeMemoryPercentage": 69}) == 31
    assert memory_used_percent({"MemoryStatus": {"Total": 200, "Free": 50}}) == 75
    assert memory_used_percent(None) is None


def test_accumulate_survives_reboot() -> None:
    state: dict = {}
    assert accumulate(state, "x", 100) == 100
    assert accumulate(state, "x", 150) == 150
    assert accumulate(state, "x", 20) == 170  # modem rebooted
    assert accumulate(state, "x", 50) == 200


def test_failure_detection() -> None:
    assert is_failure("04.12.2026 18:41:00 INF DOCSIS 0 MDD message timeout")
    assert is_failure("x CM-STATUS message sent. Event Type Code: 2; Chan ID: 1")
    assert not is_failure("x CM-STATUS message sent. Event Type Code: 4; Chan ID: 1")
    assert not is_failure("x Dynamic Range Window violation")


def test_parse_event_log_keeps_history() -> None:
    now = datetime(2026, 12, 4, 12, 0, tzinfo=TZ)
    seen: dict = {}
    res = parse_event_log(make_poll(log_date="04.12.2026")["event_log"], seen, now, TZ, tail=3)
    # T3 timeout + MDD timeout; CM-STATUS 4 is a recovery; 2013 lines have no real time
    assert res["failures_24h"] == 2
    assert res["last_failure_time"] == datetime(2026, 12, 4, 10, 6, tzinfo=TZ)
    assert res["last_failure"].startswith("INF DOCSIS 0 MDD")
    assert not any("login" in ln.lower() for ln in res["log_tail"])

    # The log is lost on a power cycle: failures already seen stay counted.
    res = parse_event_log("", seen, now + timedelta(hours=1), TZ)
    assert res["failures_24h"] == 2
    # ...for 24 h in the counter, and dropped from memory after 48 h.
    res = parse_event_log("", seen, now + timedelta(hours=30), TZ)
    assert res["failures_24h"] == 0
    assert res["last_failure_time"] is not None
    res = parse_event_log("", seen, now + timedelta(hours=50), TZ)
    assert res["last_failure_time"] is None
