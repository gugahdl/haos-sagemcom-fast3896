"""Sensors of the Sagemcom F@st 3896."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfInformation
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import Fast3896ConfigEntry
from .entity import Fast3896Entity

UNIT_DB = "dB"
UNIT_DBMV = "dBmV"


@dataclass(frozen=True, kw_only=True)
class Fast3896SensorDescription(SensorEntityDescription):
    """Sensor description with value and attribute getters."""

    value_fn: Callable[[dict[str, Any]], Any]
    attrs_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None
    needs_event_log: bool = False


def _channels(d: dict[str, Any]) -> dict[str, Any]:
    return {"downstream": d.get("downstreams"), "upstream": d.get("upstreams")}


SENSORS: tuple[Fast3896SensorDescription, ...] = (
    Fast3896SensorDescription(
        key="docsis_status",
        translation_key="docsis_status",
        value_fn=lambda d: d.get("status"),
        attrs_fn=lambda d: {"boot_state": d.get("boot_state")},
    ),
    Fast3896SensorDescription(
        key="snr_min",
        translation_key="snr_min",
        native_unit_of_measurement=UNIT_DB,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: d.get("snr_min"),
        attrs_fn=_channels,
    ),
    Fast3896SensorDescription(
        key="ds_power_min",
        translation_key="ds_power_min",
        native_unit_of_measurement=UNIT_DBMV,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: d.get("ds_power_min"),
    ),
    Fast3896SensorDescription(
        key="ds_power_max",
        translation_key="ds_power_max",
        native_unit_of_measurement=UNIT_DBMV,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: d.get("ds_power_max"),
    ),
    Fast3896SensorDescription(
        key="us_power_min",
        translation_key="us_power_min",
        native_unit_of_measurement=UNIT_DBMV,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("us_power_min"),
    ),
    Fast3896SensorDescription(
        key="us_power_max",
        translation_key="us_power_max",
        native_unit_of_measurement=UNIT_DBMV,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: d.get("us_power_max"),
    ),
    Fast3896SensorDescription(
        key="ds_locked",
        translation_key="ds_locked",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("ds_locked"),
        attrs_fn=lambda d: {"total": d.get("ds_channels")},
    ),
    Fast3896SensorDescription(
        key="us_locked",
        translation_key="us_locked",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("us_locked"),
        attrs_fn=lambda d: {"total": d.get("us_channels")},
    ),
    Fast3896SensorDescription(
        key="uncorrectable_total",
        translation_key="uncorrectable_total",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda d: d.get("uncorrectable_total"),
        attrs_fn=lambda d: {"since_last_reboot": d.get("uncorrectable")},
    ),
    Fast3896SensorDescription(
        key="corrected",
        translation_key="corrected",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("corrected"),
    ),
    Fast3896SensorDescription(
        key="download_total",
        translation_key="download_total",
        device_class=SensorDeviceClass.DATA_SIZE,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        suggested_display_precision=2,
        value_fn=lambda d: d.get("download_total"),
    ),
    Fast3896SensorDescription(
        key="upload_total",
        translation_key="upload_total",
        device_class=SensorDeviceClass.DATA_SIZE,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        suggested_display_precision=2,
        value_fn=lambda d: d.get("upload_total"),
    ),
    Fast3896SensorDescription(
        key="online_since",
        translation_key="online_since",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: d.get("online_since"),
    ),
    Fast3896SensorDescription(
        key="last_reboot_cause",
        translation_key="last_reboot_cause",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("last_reboot_cause"),
        attrs_fn=lambda d: {"source": d.get("last_reboot_source")},
    ),
    Fast3896SensorDescription(
        key="reboot_count",
        translation_key="reboot_count",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda d: d.get("reboot_count"),
    ),
    Fast3896SensorDescription(
        key="software_version",
        translation_key="software_version",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("software_version"),
    ),
    Fast3896SensorDescription(
        key="memory_used",
        translation_key="memory_used",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("memory_used"),
    ),
    Fast3896SensorDescription(
        key="failures_24h",
        translation_key="failures_24h",
        state_class=SensorStateClass.MEASUREMENT,
        needs_event_log=True,
        value_fn=lambda d: d.get("failures_24h"),
    ),
    Fast3896SensorDescription(
        key="last_failure",
        translation_key="last_failure",
        device_class=SensorDeviceClass.TIMESTAMP,
        needs_event_log=True,
        value_fn=lambda d: d.get("last_failure_time"),
        attrs_fn=lambda d: {"event": d.get("last_failure"), "log": d.get("log_tail")},
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: Fast3896ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    log_enabled = (coordinator.data or {}).get("event_log_enabled", True)
    async_add_entities(
        Fast3896Sensor(coordinator, desc)
        for desc in SENSORS
        if log_enabled or not desc.needs_event_log
    )


class Fast3896Sensor(Fast3896Entity, SensorEntity):
    """A value read from the modem."""

    entity_description: Fast3896SensorDescription
    # Channel tables and log lines change every poll and would bloat the recorder.
    _unrecorded_attributes = frozenset({"downstream", "upstream", "log"})

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data or {})

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator.data or {})
