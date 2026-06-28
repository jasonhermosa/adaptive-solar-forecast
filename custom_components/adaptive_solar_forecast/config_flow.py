"""Config flow for Adaptive Solar Forecast."""

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_HISTORY_DAYS,
    CONF_HOME_LOAD_ENTITY,
    CONF_SOLAR_POWER_ENTITY,
    CONF_WEATHER_ENTITY,
    DEFAULT_HISTORY_DAYS,
    DEFAULT_HOME_LOAD_ENTITY,
    DEFAULT_SOLAR_POWER_ENTITY,
    DEFAULT_WEATHER_ENTITY,
    DOMAIN,
)


class AdaptiveSolarForecastConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        if user_input is not None:
            await self.async_set_unique_id("home")
            self._abort_if_unique_id_configured()
            title = user_input.pop(CONF_NAME)
            return self.async_create_entry(title=title, data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_NAME, default="Home Solar Forecast"): str,
                    vol.Required(
                        CONF_SOLAR_POWER_ENTITY, default=DEFAULT_SOLAR_POWER_ENTITY
                    ): str,
                    vol.Required(
                        CONF_HOME_LOAD_ENTITY, default=DEFAULT_HOME_LOAD_ENTITY
                    ): str,
                    vol.Required(
                        CONF_WEATHER_ENTITY, default=DEFAULT_WEATHER_ENTITY
                    ): str,
                    vol.Required(
                        CONF_HISTORY_DAYS, default=DEFAULT_HISTORY_DAYS
                    ): vol.All(vol.Coerce(int), vol.Range(min=7, max=60)),
                }
            ),
        )
