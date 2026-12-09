"""Config flow for Virtual Triggers."""

from __future__ import annotations

from typing import Any

try:  # Newer Home Assistant releases replaced voluptuous with probatio.
    import probatio as vol
except ImportError:  # Older releases.
    import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    SubentryFlowResult,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import callback

from .const import DOMAIN, SUBENTRY_BUTTON


def _name_schema(default: str | None = None) -> vol.Schema:
    key = (
        vol.Required(CONF_NAME)
        if default is None
        else vol.Required(CONF_NAME, default=default)
    )
    return vol.Schema({key: str})


class VirtualTriggersConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create a virtual device (one config entry per device)."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the device name."""
        errors: dict[str, str] = {}
        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            if not name:
                errors[CONF_NAME] = "empty_name"
            elif any(
                e.title.casefold() == name.casefold()
                for e in self._async_current_entries(include_ignore=False)
            ):
                errors[CONF_NAME] = "name_exists"
            else:
                return self.async_create_entry(title=name, data={})

        return self.async_show_form(
            step_id="user", data_schema=_name_schema(), errors=errors
        )

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Buttons are added to a device as subentries."""
        return {SUBENTRY_BUTTON: ButtonSubentryFlowHandler}


class ButtonSubentryFlowHandler(ConfigSubentryFlow):
    """Add or rename a button on a virtual device."""

    def _name_taken(self, name: str, ignore_id: str | None = None) -> bool:
        return any(
            sub.subentry_type == SUBENTRY_BUTTON
            and sub_id != ignore_id
            and sub.title.casefold() == name.casefold()
            for sub_id, sub in self._get_entry().subentries.items()
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Add a button."""
        errors: dict[str, str] = {}
        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            if not name:
                errors[CONF_NAME] = "empty_name"
            elif self._name_taken(name):
                errors[CONF_NAME] = "name_exists"
            else:
                return self.async_create_entry(title=name, data={})

        return self.async_show_form(
            step_id="user", data_schema=_name_schema(), errors=errors
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Rename a button. Its entity ID and unique ID stay the same."""
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            if not name:
                errors[CONF_NAME] = "empty_name"
            elif self._name_taken(name, ignore_id=subentry.subentry_id):
                errors[CONF_NAME] = "name_exists"
            else:
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=name
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_name_schema(default=subentry.title),
            errors=errors,
        )
