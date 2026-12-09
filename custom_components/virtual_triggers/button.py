"""Button entities for Virtual Triggers."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_BUTTONS, CONF_HIDE_BUTTONS, DEFAULT_HIDE_BUTTONS, DOMAIN


def _unique_id(entry: ConfigEntry, button_id: str) -> str:
    return f"{entry.entry_id}_{button_id}"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create one button entity per configured button, and drop removed ones."""
    buttons: dict[str, str] = entry.options.get(CONF_BUTTONS, {})

    expected = {_unique_id(entry, button_id) for button_id in buttons}
    ent_reg = er.async_get(hass)
    for reg_entry in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
        if reg_entry.unique_id not in expected:
            ent_reg.async_remove(reg_entry.entity_id)

    async_add_entities(
        VirtualTriggerButton(entry, button_id, name)
        for button_id, name in buttons.items()
    )


class VirtualTriggerButton(ButtonEntity):
    """A button whose only job is to be pressed.

    Pressing it updates its state (the press timestamp), which fires the
    button's "pressed" device trigger. Nothing else happens.
    """

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_icon = "mdi:gesture-tap-button"

    def __init__(self, entry: ConfigEntry, button_id: str, name: str) -> None:
        """Initialize the button."""
        self._attr_unique_id = _unique_id(entry, button_id)
        self._attr_name = name
        # Only applies when the entity is first registered; the Settings step
        # of the options flow updates buttons that already exist.
        self._attr_entity_registry_visible_default = not entry.options.get(
            CONF_HIDE_BUTTONS, DEFAULT_HIDE_BUTTONS
        )
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)})

    async def async_press(self) -> None:
        """Handle the press. The state change is the whole point."""
