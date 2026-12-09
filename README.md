# <img src="https://raw.githubusercontent.com/swiss6th/ha-virtual-triggers/main/custom_components/virtual_triggers/brand/icon.png" alt="" width="40" height="40" align="absmiddle"> Virtual Triggers

A Home Assistant custom integration for virtual devices that have buttons.
Each button gives its device a "pressed" device trigger. The main use is
HomeKit Bridge, which shows device triggers as Stateless Programmable Switch
buttons. You can assign a HomeKit scene to each button and press it from a
Home Assistant automation.

Requires Home Assistant 2025.3 or newer.

## Install

### With the Marketplace (Home Assistant 2026.11 or newer)

Virtual Triggers isn't listed in the Marketplace catalog, so add this
repository as a custom repository:

1. Go to **Settings → Marketplace**.
2. Select **Add from link** at the top of the page.
3. Paste `https://github.com/swiss6th/ha-virtual-triggers` into the text field
   and confirm.
4. Find **Virtual Triggers** in the Marketplace and download it.
5. Restart Home Assistant if you're asked to.

The Marketplace then shows updates to Virtual Triggers like any other
download.

### Manually

1. Download this repository (**Code → Download ZIP**) and extract it.
2. Copy the `custom_components/virtual_triggers` folder into the
   `custom_components` folder of your Home Assistant config directory.
   Create that folder if it doesn't exist.
3. Restart Home Assistant.

To update, replace the folder with the newer version and restart again.

## Use

1. **Settings → Devices & services → Add integration → Virtual Triggers.**
   Enter a device name, for example "HomeKit Scenes". Each virtual device is
   its own entry. To add another, use **Add entry** on the integration page.
2. On the integration page, select the device entry's **Configure** (cog)
   button to add, rename or remove buttons. Renaming keeps the entity ID.
   To remove a device, delete its entry.

   The same menu has **Button visibility**, where hiding buttons is on by
   default.
   Hidden buttons stay out of automatically generated dashboards but still
   work in automations and as HomeKit Bridge triggers.
3. Press a button from an automation:

   ```yaml
   action: button.press
   target:
     entity_id: button.homekit_scenes_movie_night
   ```

## HomeKit Bridge

1. Open the HomeKit Bridge entry's options (**Configure**) and add the virtual
   device under **Devices**. You need Advanced mode turned on in your user
   profile to see this field.
2. In the Home app, open the accessory and set each button's **Single Press**
   action to a scene.
3. After you add or remove buttons on a device that's already exposed, reload
   the HomeKit Bridge entry so HomeKit sees the change.

Only virtual devices you add under HomeKit Bridge's Devices option are exposed
as programmable switches. HomeKit Bridge doesn't expose hidden entities, so with
**Hide buttons** on, the buttons don't also show up as plain switches. If you
turn it off and HomeKit Bridge exposes the `button` domain, exclude these
button entities from the bridge.
