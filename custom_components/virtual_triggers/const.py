"""Constants for the Virtual Triggers integration."""

DOMAIN = "virtual_triggers"

# entry.options[CONF_BUTTONS] maps a stable button id to its name.
CONF_BUTTONS = "buttons"

# Whether buttons are hidden. Hidden buttons still provide their "pressed"
# device trigger (so HomeKit Bridge still sees them), but stay out of
# auto-generated dashboards and aren't exposed by HomeKit Bridge as switches.
CONF_HIDE_BUTTONS = "hide_buttons"
DEFAULT_HIDE_BUTTONS = True

MANUFACTURER = "Virtual Triggers"
MODEL = "Virtual device"
