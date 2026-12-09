# Virtual Triggers

A Home Assistant custom integration for virtual devices that have buttons.
Each button gives its device a "pressed" device trigger. The main use is
HomeKit Bridge, which shows device triggers as Stateless Programmable Switch
buttons. You can assign a HomeKit scene to each button and press it from a
Home Assistant automation.

Requires Home Assistant 2025.3 or newer (config subentries).

## Install

**Manually:** copy `custom_components/virtual_triggers` into the
`custom_components` folder of your Home Assistant config directory (create the
folder if it doesn't exist), then restart Home Assistant.

**With HACS:** push this folder to a GitHub repository, then add it in HACS
as a custom repository of type "Integration".

## Use

1. **Settings → Devices & services → Add integration → Virtual Triggers.**
   Enter a device name, for example "HomeKit Scenes". Repeat for each virtual
   device you want.
2. On the integration page, use **⋮ → Add button** on a device entry to add a
   button, for example "Movie Night".
   - **Rename** a button: open the button's menu and choose Reconfigure. Its
     entity ID stays the same.
   - **Remove** a button: open the button's menu and choose Delete.
   - **Remove** a device: delete its entry.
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
as programmable switches. If HomeKit Bridge also exposes the `button` domain as
entities, each button shows up a second time as a plain switch, so exclude
these button entities from the bridge.
