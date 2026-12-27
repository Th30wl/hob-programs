"""One sensor that carries everything the hob dashboard shows."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity

from .const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from .hob import Hob

# Reads values already in memory; nothing is sent to the hob.
SCAN_INTERVAL = timedelta(seconds=1)
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001
    entry: ConfigEntry[Hob],
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensor."""
    async_add_entities([HobStatusSensor(entry)], update_before_add=True)


class HobStatusSensor(SensorEntity):
    """Off, ready, waiting to be turned on, waiting for the tap on the glass, or cooking."""

    _attr_name = "Hob programs"
    _attr_translation_key = "status"
    _attr_icon = "mdi:stove"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["off", "ready", "turn_on", "waiting", "cooking"]
    _unrecorded_attributes = frozenset({"zones", "pending", "error", "child_lock"})

    def __init__(self, entry: ConfigEntry[Hob]) -> None:
        self._hob = entry.runtime_data
        self._attr_unique_id = f"{DOMAIN}_status"

    async def async_update(self) -> None:
        """Take a new snapshot."""
        snapshot = self._hob.snapshot()
        self._attr_available = snapshot is not None
        if snapshot is not None:
            self._attr_native_value = snapshot.pop("state")
            self._attr_extra_state_attributes = snapshot
