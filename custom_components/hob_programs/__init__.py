"""Send cooking programs to a Bosch hob with the right zone, temperature and timer."""

from __future__ import annotations

from typing import TYPE_CHECKING

import probatio
from homeassistant.const import Platform
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .const import CONF_LANGUAGE, DOMAIN, MAX_MINUTES, ZONES
from .hob import Hob
from .texts import MESSAGES, pick_language

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant, ServiceCall
    from homeassistant.helpers.typing import ConfigType

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.SENSOR]

SEND_SCHEMA = probatio.Schema(
    {
        probatio.Required("program"): cv.string,
        probatio.Required("zone"): probatio.All(probatio.Coerce(int), probatio.In(ZONES)),
        probatio.Optional("minutes", default=0): probatio.All(
            probatio.Coerce(float), probatio.Coerce(int), probatio.Range(min=0, max=MAX_MINUTES)
        ),
        probatio.Optional("level"): probatio.Any(None, cv.string),
    }
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:  # noqa: ARG001
    """Register the actions."""

    def _hob() -> Hob:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise HomeAssistantError(
                MESSAGES[pick_language(None, hass.config.language)]["not_loaded"]
            )
        return entries[0].runtime_data

    async def send_program(call: ServiceCall) -> None:
        await _hob().send(
            call.data["program"].strip().lower(),
            call.data["zone"],
            call.data["minutes"],
            call.data.get("level") or None,
        )

    hass.services.async_register(DOMAIN, "send_program", send_program, SEND_SCHEMA)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry[Hob]) -> bool:
    """Set up from the UI."""
    setting = entry.options.get(CONF_LANGUAGE, entry.data.get(CONF_LANGUAGE))
    entry.runtime_data = Hob(hass, pick_language(setting, hass.config.language))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry[Hob]) -> bool:
    """Unload."""
    entry.runtime_data.stop_waiting()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
