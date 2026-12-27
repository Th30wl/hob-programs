"""Setup and options: only the language has to be chosen."""

from __future__ import annotations

from typing import Any

import probatio
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import SelectSelector, SelectSelectorConfig

from .const import CONF_LANGUAGE, DOMAIN, LANGUAGE_AUTO
from .texts import LANGUAGES


def _schema(current: str) -> probatio.Schema:
    return probatio.Schema(
        {
            probatio.Required(CONF_LANGUAGE, default=current): SelectSelector(
                SelectSelectorConfig(options=[LANGUAGE_AUTO, *LANGUAGES], translation_key="language")
            )
        }
    )


class HobProgramsConfigFlow(ConfigFlow, domain=DOMAIN):
    """The hob itself comes from Home Connect Local."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:  # noqa: ARG004
        """Change the language later."""
        return HobProgramsOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose the language."""
        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=_schema(LANGUAGE_AUTO))
        return self.async_create_entry(title="Hob Programs", data={}, options=user_input)


class HobProgramsOptionsFlow(OptionsFlowWithReload):
    """Change the language."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose the language."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = self.config_entry.options.get(CONF_LANGUAGE, LANGUAGE_AUTO)
        return self.async_show_form(step_id="init", data_schema=_schema(current))
