"""Button entities for Virtual Triggers."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN, SUBENTRY_BUTTON


def _unique_id(entry: ConfigEntry, subentry_id: str) -> str:
    return f"{entry.entry_id}_{subentry_id}"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create one button entity per button subentry.

    Home Assistant lets a device belong to only one config subentry, and every
    entity on a device must belong to the device's subentry. All buttons share
    one device, so the device and all button entities stay on the config entry
    itself (no subentry). Because of that, Home Assistant doesn't remove a
    button's entity when its subentry is deleted; stale entities are removed
    here instead.
    """
    buttons = [
        VirtualTriggerButton(entry, subentry_id, subentry)
        for subentry_id, subentry in entry.subentries.items()
        if subentry.subentry_type == SUBENTRY_BUTTON
    ]

    expected = {_unique_id(entry, sub_id) for sub_id in entry.subentries}
    ent_reg = er.async_get(hass)
    for reg_entry in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
        if reg_entry.unique_id not in expected:
            ent_reg.async_remove(reg_entry.entity_id)

    async_add_entities(buttons)


class VirtualTriggerButton(ButtonEntity):
    """A button whose only job is to be pressed.

    Pressing it updates its state (the press timestamp), which fires the
    button's "pressed" device trigger. Nothing else happens.
    """

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_icon = "mdi:gesture-tap-button"

    def __init__(
        self, entry: ConfigEntry, subentry_id: str, subentry: ConfigSubentry
    ) -> None:
        """Initialize the button."""
        self._attr_unique_id = _unique_id(entry, subentry_id)
        self._attr_name = subentry.title
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)})

    async def async_press(self) -> None:
        """Handle the press. The state change is the whole point."""
