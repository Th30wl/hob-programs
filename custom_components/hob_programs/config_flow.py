"""One click setup."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import DOMAIN


class HobProgramsConfigFlow(ConfigFlow, domain=DOMAIN):
    """Nothing to configure: the hob comes from Home Connect Local."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Confirm."""
        if user_input is None:
            return self.async_show_form(step_id="user")
        return self.async_create_entry(title="Šporet programi", data={})
