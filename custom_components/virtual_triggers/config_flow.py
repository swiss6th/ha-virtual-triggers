"""Config and options flows for Virtual Triggers."""

from __future__ import annotations

from typing import Any
import uuid

try:  # Newer Home Assistant releases replaced voluptuous with probatio.
    import probatio as vol
except ImportError:  # Older releases.
    import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    BooleanSelector,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import CONF_BUTTONS, CONF_HIDE_BUTTONS, DEFAULT_HIDE_BUTTONS, DOMAIN

CONF_BUTTON = "button"


def _name_schema(default: str | None = None) -> vol.Schema:
    key = (
        vol.Required(CONF_NAME)
        if default is None
        else vol.Required(CONF_NAME, default=default)
    )
    return vol.Schema({key: str})


class VirtualTriggersConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create a virtual device (one config entry per device)."""

    VERSION = 2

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
                return self.async_create_entry(
                    title=name,
                    data={},
                    options={
                        CONF_BUTTONS: {},
                        CONF_HIDE_BUTTONS: DEFAULT_HIDE_BUTTONS,
                    },
                )

        return self.async_show_form(
            step_id="user", data_schema=_name_schema(), errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Buttons are managed from the entry's Configure menu."""
        return VirtualTriggersOptionsFlow()


class VirtualTriggersOptionsFlow(OptionsFlow):
    """Add, rename and remove a virtual device's buttons."""

    @property
    def _buttons(self) -> dict[str, str]:
        return dict(self.config_entry.options.get(CONF_BUTTONS, {}))

    def _button_selector(self, multiple: bool = False) -> SelectSelector:
        return SelectSelector(
            SelectSelectorConfig(
                options=[
                    SelectOptionDict(value=button_id, label=name)
                    for button_id, name in sorted(
                        self._buttons.items(), key=lambda item: item[1].casefold()
                    )
                ],
                multiple=multiple,
                mode=SelectSelectorMode.LIST if multiple else SelectSelectorMode.DROPDOWN,
            )
        )

    def _name_error(self, name: str, ignore_id: str | None = None) -> str | None:
        if not name:
            return "empty_name"
        if any(
            button_id != ignore_id and existing.casefold() == name.casefold()
            for button_id, existing in self._buttons.items()
        ):
            return "name_exists"
        return None

    def _save(self, buttons: dict[str, str]) -> ConfigFlowResult:
        return self.async_create_entry(
            data={**self.config_entry.options, CONF_BUTTONS: buttons}
        )

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the menu. Rename and remove only appear once there are buttons."""
        menu_options = ["add_button"]
        if self._buttons:
            menu_options += ["rename_button", "remove_button"]
        menu_options.append("visibility")
        return self.async_show_menu(step_id="init", menu_options=menu_options)

    async def async_step_add_button(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Add a button."""
        errors: dict[str, str] = {}
        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            if error := self._name_error(name):
                errors[CONF_NAME] = error
            else:
                return self._save({**self._buttons, uuid.uuid4().hex: name})

        return self.async_show_form(
            step_id="add_button", data_schema=_name_schema(), errors=errors
        )

    async def async_step_rename_button(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Rename a button. Its entity ID stays the same."""
        errors: dict[str, str] = {}
        if user_input is not None:
            button_id = user_input[CONF_BUTTON]
            name = user_input[CONF_NAME].strip()
            if button_id not in self._buttons:
                errors[CONF_BUTTON] = "unknown_button"
            elif error := self._name_error(name, ignore_id=button_id):
                errors[CONF_NAME] = error
            else:
                return self._save({**self._buttons, button_id: name})

        return self.async_show_form(
            step_id="rename_button",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_BUTTON): self._button_selector(),
                    vol.Required(CONF_NAME): str,
                }
            ),
            errors=errors,
        )

    async def async_step_remove_button(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Remove one or more buttons."""
        if user_input is not None:
            remove = set(user_input.get(CONF_BUTTONS, []))
            return self._save(
                {
                    button_id: name
                    for button_id, name in self._buttons.items()
                    if button_id not in remove
                }
            )

        return self.async_show_form(
            step_id="remove_button",
            data_schema=vol.Schema(
                {vol.Optional(CONF_BUTTONS): self._button_selector(multiple=True)}
            ),
        )

    async def async_step_visibility(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose whether this device's buttons are hidden."""
        hide = self.config_entry.options.get(CONF_HIDE_BUTTONS, DEFAULT_HIDE_BUTTONS)
        if user_input is not None:
            new_hide = user_input[CONF_HIDE_BUTTONS]
            if new_hide != hide:
                self._apply_hidden(new_hide)
            return self.async_create_entry(
                data={**self.config_entry.options, CONF_HIDE_BUTTONS: new_hide}
            )

        return self.async_show_form(
            step_id="visibility",
            data_schema=vol.Schema(
                {vol.Required(CONF_HIDE_BUTTONS, default=hide): BooleanSelector()}
            ),
        )

    def _apply_hidden(self, hide: bool) -> None:
        """Hide or unhide this device's existing buttons.

        Buttons the user hid themselves (in the entity's settings) stay hidden.
        """
        ent_reg = er.async_get(self.hass)
        for reg_entry in er.async_entries_for_config_entry(
            ent_reg, self.config_entry.entry_id
        ):
            if hide and reg_entry.hidden_by is None:
                ent_reg.async_update_entity(
                    reg_entry.entity_id, hidden_by=er.RegistryEntryHider.INTEGRATION
                )
            elif not hide and reg_entry.hidden_by is er.RegistryEntryHider.INTEGRATION:
                ent_reg.async_update_entity(reg_entry.entity_id, hidden_by=None)
