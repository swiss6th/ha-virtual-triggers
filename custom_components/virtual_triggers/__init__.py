"""Virtual Triggers: virtual devices with buttons that expose device triggers.

Each config entry is one virtual device. Its buttons are kept in the entry's
options and managed from the entry's Configure menu. Each button is a button
entity, which gives the device a "pressed" device trigger that integrations
such as HomeKit Bridge can expose (as a StatelessProgrammableSwitch).
"""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import CONF_BUTTONS, DOMAIN, MANUFACTURER, MODEL, SUBENTRY_BUTTON

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.BUTTON]


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Move buttons from config subentries (version 1) to options (version 2).

    Button ids are kept, so entity IDs and HomeKit button assignments survive.
    """
    if entry.version > 2:
        return False

    if entry.version == 1:
        button_subentries = {
            sub_id: sub
            for sub_id, sub in entry.subentries.items()
            if sub.subentry_type == SUBENTRY_BUTTON
        }
        hass.config_entries.async_update_entry(
            entry,
            options={
                **entry.options,
                CONF_BUTTONS: {
                    sub_id: sub.title for sub_id, sub in button_subentries.items()
                },
            },
            version=2,
        )
        for sub_id in button_subentries:
            hass.config_entries.async_remove_subentry(entry, sub_id)
        _LOGGER.debug(
            "Migrated %s buttons of %s to options", len(button_subentries), entry.title
        )

    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a virtual device from a config entry."""
    # Create the device up front so it exists even before any button is added.
    # config_subentry_id=None keeps it on the entry itself, and moves it back
    # there if version 1.0.0 had attached it to a button subentry.
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        config_subentry_id=None,
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer=MANUFACTURER,
        model=MODEL,
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Changing buttons (options) or renaming the entry updates the entry;
    # reload so entities and the device name follow.
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the entry when it changes."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
