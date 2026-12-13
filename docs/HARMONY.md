# Coming from a Harmony remote

Back to the [README](../README.md).

The concepts carry over almost one to one:

| Harmony | Easy AV Control |
|---------|-----------|
| Device | Device: entity, power outlet, readiness check, boot and cool-down time |
| Activity | Activity: its devices in power-on order, then steps |
| Power-on order and inter-device delay | Device order; readiness check instead of a fixed delay, `delay_after_on` where a device needs one |
| Inputs and settings of an activity | Steps: `set_source`, `set_sound_mode`, `set_volume` |
| Switching between activities | Smart switching: only devices the new activity does not use are switched off |
| Button mapping per activity | Button groups (`volume`, `channels`, `transport`, `navigation`) routed to a device per activity |
| Favorite channels and custom buttons | Extra buttons, quick select for inputs and apps |
| Help button for devices out of sync | Not needed: devices report their real state through their Home Assistant integrations, and a device that is already on is not toggled |
| Harmony remote | The card in the browser and the Home Assistant app, wall buttons through `toggle_activity` and `send_command` |

To start the activity from the Harmony remote, add **Started by** in its Flow and pick the same select: its activity starts the activity, `power_off` shuts it down. A Harmony activity that only switches the devices you control with the remote (the streamer) keeps Harmony's infrared power commands out of the way of Easy AV Control's order.

A Harmony Hub itself can be a device: add its **Activities** select (`select.harmony_hub_activities`, found by Detect integrations). Startup selects its activity, so the Harmony remote works with the devices in it; Shutdown selects `power_off`, which also turns off the devices in that Harmony activity.

Devices that only understand infrared keep working through any Home Assistant integration that sends IR codes, such as a Harmony Hub or a Broadlink: an own command calls `remote.send_command` on it (see [Own commands and buttons](REFERENCE.md#own-commands-and-buttons)):

```yaml
devices:
  onkyo:
    entity_id: media_player.onkyo_receiver
    commands:
      volume_up:
        action: remote.send_command
        target: {entity_id: remote.harmony_hub}
        data: {device: Onkyo AV Receiver, command: VolumeUp}
```
