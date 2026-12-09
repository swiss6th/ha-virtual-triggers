"""Virtual Triggers: virtual devices with buttons that expose device triggers.

Each config entry is one virtual device. Each "button" config subentry adds a
button entity to that device. Button entities give the device a "pressed"
device trigger, which integrations such as HomeKit Bridge can expose (as a
StatelessProgrammableSwitch).
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN, MANUFACTURER, MODEL

PLATFORMS: list[Platform] = [Platform.BUTTON]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a virtual device from a config entry."""
    # Create the device up front so it exists even before any button is added.
    # It belongs to the entry itself, not to any button subentry (see button.py).
    # Passing config_subentry_id=None also moves the device back to the entry
    # if version 1.0.0 had attached it to a button subentry.
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        config_subentry_id=None,
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer=MANUFACTURER,
        model=MODEL,
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Adding, renaming or removing a button (subentry), or renaming the entry,
    # updates the entry; reload so entities and the device name follow.
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the entry when it changes."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
