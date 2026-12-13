<h1 align="center">Easy AV Control (Ltek)</h1>

<p align="center">
  <strong>Activities and scenes for complex AV systems, with visibility and control</strong><br>
  A Harmony remote replacement for Home Assistant. It finds the devices of your audio and video integrations, knows what their entities mean, starts and stops whole activities in the right order, and shows you what happened and how long it took. NO YAML required.
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=Ltek&repository=easy-av-control&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open your Home Assistant instance and open this repository in HACS."></a>
</p>

Coming from a Harmony remote? See [Coming from Harmony](docs/HARMONY.md).

---

### ✨ Highlights

- 🎬 **Activities** — "TV", "Movie", "Music": one tap powers the devices an activity needs in order, waits until they are really ready, sets source, sound mode and volume, and runs your Home Assistant actions
- 🔎 **Finds your devices** — Detect integrations lists what Home Assistant has; built-in profiles for JVC, Lumagen, StormAudio, Harmony, Android TV, Yamaha MusicCast, Google Cast and any media player say which entity shows that a device is on and what its states mean
- 🧭 **Flow** — every step of a start, a switch and a stop, before you save and live while it runs, on the panel and on the card
- ⏱️ **Reports** — how long each device took to come on, show a picture and lock its signal, run after run, as a time line per start
- 🖼️ **Picture ready** — a sensor that turns on when the activity is active and the picture is really up, not when the steps are done
- 🐕 **Watchdog and Monitoring** — a device left on, lost, in error, a picture that went away, or nothing playing for too long; each turns on a sensor, and a notification can follow with buttons to answer it
- 🔌 **Power outlets done right** — devices on switched outlets boot together, a projector keeps its power for its cool-down, an outlet shared with another room stays on while that room needs it
- 🔀 **Switching, not restarting** — going from TV to Music switches off only what Music does not use
- 🎛️ **Remote card included** — shows only what the running activity offers: volume, arrows, channels, playback, your own buttons and device settings
- 🔁 **Harmony friendly** — start an activity from the Harmony remote, or use a Harmony Hub as a device
- 🧱 **Wall buttons and automations** — every room is a switch, a select and a sensor, and actions send a button to the right device
- 🛠️ **Set up in the UI** — a sidebar panel with Home Assistant's own pickers, a Quick Start that checks what is left, and a built-in guide

---

## 📚 Table of Contents

- [Screenshots](#-screenshots)
- [Terms](#-terms) — the words used on every page
- [Features at a Glance](#features-at-a-glance)
- [How an activity runs](#-how-an-activity-runs)
- [Finds your devices](#-finds-your-devices)
- [Flow and Reports](#-flow-and-reports)
- [Watchdog and Monitoring](#-watchdog-and-monitoring)
- [Remote card](#-remote-card)
- [Entities and Actions](#-entities-and-actions) — for your automations
- [Installation](#installation) — HACS + manual
- [Documentation](#documentation)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [License](#license)

---

## 📸 Screenshots

<!-- SCREENSHOTS:START -->

The pictures show made-up devices, so names and values on yours will differ.

**See what a start does**

<table>
  <tr>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/panel-activity-running.png" width="100%" alt="The Flow of an activity: every step, in order, and where the start is right now."><br>
      <sub>The Flow of an activity: every step, in order, and where the start is right now.</sub>
    </td>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/panel-card-flow-live.png" width="100%" alt="The same Flow on the dashboard card while the room starts: what is done, what runs, what is next."><br>
      <sub>The same Flow on the dashboard card while the room starts: what is done, what runs, what is next.</sub>
    </td>
  </tr>
</table>

**Finds your devices**

<table>
  <tr>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/panel-quick-start.png" width="100%" alt="Quick Start checks the system and applies the automatic steps: devices found, status readable, nothing else switching them."><br>
      <sub>Quick Start checks the system and applies the automatic steps: devices found, status readable, nothing else switching them.</sub>
    </td>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/panel-profiles.png" width="100%" alt="Profiles tell Easy AV Control what an integration's entities say: JVC, Lumagen, StormAudio, Harmony, Android TV and more."><br>
      <sub>Profiles tell Easy AV Control what an integration's entities say: JVC, Lumagen, StormAudio, Harmony, Android TV and more.</sub>
    </td>
  </tr>
</table>

**Measure and watch**

<table>
  <tr>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/panel-reports-startup.png" width="100%" alt="Reports: each start as a time line per device, with the moments the video and audio locked."><br>
      <sub>Reports: each start as a time line per device, with the moments the video and audio locked.</sub>
    </td>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/panel-reports-devices.png" width="100%" alt="How long each device takes to come on, to show a picture and to lock its signal, run after run."><br>
      <sub>How long each device takes to come on, to show a picture and to lock its signal, run after run.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/panel-watchdog.png" width="100%" alt="Watchdog: a device left on, lost or in error turns on a sensor, and a notification can follow."><br>
      <sub>Watchdog: a device left on, lost or in error turns on a sensor, and a notification can follow.</sub>
    </td>
    <td></td>
  </tr>
</table>

**The remote**

<table>
  <tr>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/card-dark.gif" width="100%" alt="The dashboard card starting an activity."><br>
      <sub>The dashboard card starting an activity.</sub>
    </td>
    <td align="center" valign="top" width="50%">
      <img src="screenshots/card-dpad-dark.png" width="100%" alt="Arrow keys, volume and playback go to the device the running activity uses for them."><br>
      <sub>Arrow keys, volume and playback go to the device the running activity uses for them.</sub>
    </td>
  </tr>
</table>

<!-- SCREENSHOTS:END -->

---

## 📖 Terms

| Term | Meaning |
|---|---|
| **Room** | The place the devices are in. One virtual device per room holds its entities |
| **Device** | A part of the system: receiver, projector, TV, streamer, lights, covers. Each has an entity, and may have a power outlet |
| **Activity** | What you want to do in a room: TV, Movie, Music. It lists its devices and what to set |
| **Profile** | What an integration's entities say about a device: which entity shows it is on, what its states mean |
| **Flow** | The steps of a start, a switch or a stop, in order, with the times |
| **Check** | Waits for a device's picture after it is on, and can keep watching it |
| **Started by** | What starts an activity from outside, e.g. a Harmony activity |
| **Watchdog** | Watches the room outside its activities: a device on while nothing uses it, or in error |
| **Monitoring** | Watches the running activity: a device lost, a picture lost, nothing playing |
| **Picture ready** | On when the activity is active and every device that counts shows its picture |

---

## Features at a Glance

| Feature | Details |
|---------|---------|
| **Quick Start** | The first page: what is set up and what is left, with an Apply for the automatic steps |
| **Detect integrations** | Compares what Home Assistant has with what the rooms use, and adds what is missing |
| **Profiles** | Built in and your own; one per integration |
| **Readiness** | Each device is switched on once its entity is available; an integration that gave up without power is reloaded |
| **Power outlets** | Parallel boot, cool-down before the outlet is cut, shared outlets stay on |
| **Smart switching** | Only what the new activity does not use is switched off |
| **Actions on start and stop** | Any Home Assistant action: covers, lights, scripts, with conditions |
| **Cancelling** | A stop during a long start takes effect at once |
| **Failure handling** | A failed check can abort the start; the room shows the reason, and **Settings → Repairs** lists missing entities |
| **Restart safe** | The running activity survives a Home Assistant restart |
| **Flow** | Shown before you save, and live on the panel and the card |
| **Reports** | Time line per start, device times, picture and signal locks, export with the full trace |
| **Picture ready** | A sensor per room for the moment the picture is up |
| **Watchdog and Monitoring** | Sensors per room and notifications with buttons |
| **Remote card** | One dashboard card per room, with a Flow view and device settings |
| **Harmony** | Started by a Harmony activity; a Harmony Hub as a device; infrared devices through any IR integration |
| **Automations** | Switch, select, sensor and scenes per room, and actions to start, stop, toggle and send a button |

---

## 🎬 How an activity runs

- **Start** — outlets come on together, each device is switched on as soon as its entity is available, in the order you set, then the sources, sound mode and volume, then your actions.
- **Switch** — going from one activity to another only touches what differs: devices the new activity does not use go off, shared ones stay on and are set again.
- **Stop** — everything shuts down in reverse order; a projector keeps its power for its cool-down, and the outlets go last.

Startup and Shutdown on the panel are held for 3 seconds so a stray tap does nothing. The Flow of the activity shows each of these, with times, before you save.

---

## 🔎 Finds your devices

**Detect integrations** looks at the integrations installed in Home Assistant, finds the AV devices among them and adds what the rooms are missing. A **profile** then tells Easy AV Control how to read a device: JVC projector, Lumagen, StormAudio, Logitech Harmony, Android TV (ADB and Remote), Yamaha MusicCast, Google Cast, PiPup and any other media player. A device with no profile still works, with fixed times. You can write a profile for another integration on the Profiles page.

---

## 🧭 Flow and Reports

The **Flow** of an activity lists what a start, a switch and a stop will do, in order: outlets, readiness checks, turn-ons, waits, sources, your actions, with the earliest and latest time of each row. It follows every change before it is saved. While an activity runs, the same Flow shows how far it is, on the panel and on the card.

**Reports** keep the last runs and the time of each device. A run is drawn as a time line per device, coloured by what the device said (off, standby, warming, on) with a mark where its picture and audio locked. A start is followed until every device is on and every video lock happened, so the total is when the room is really ready. A run can be exported with its trace for a bug report.

---

## 🐕 Watchdog and Monitoring

- **Watchdog** watches the room outside its activities: a device that is on while nothing uses it, or that reports an error.
- **Monitoring** watches the running activity: a device lost, a picture lost, nothing playing for a set time (with an optional auto-off).

Each problem turns on a sensor of the room. Quick Start installs a notifications blueprint, and a notification can follow with buttons that tell Easy AV Control what to do.

---

## 🎛️ Remote card

Add **Easy AV Control** to a dashboard (**Edit dashboard → Add card**). It shows the room's activities and, for the running one, only what it offers: volume, arrow keys, channels, playback, your own buttons and device settings such as source or sound mode. Buttons go to the device the activity uses for them. The card's editor sets what it shows, and it has the live Flow.

---

## ⚙️ Entities and Actions

One device per room, in the room's area, with these entities:

| Entity | Purpose |
|---|---|
| **Scene** (select) | Shows the running activity; pick another to switch, or — to stop |
| **Activity** (sensor) | `idle`, `starting`, `active`, `stopping` or `error`, with the current step and any warning |
| **Active** (switch) | On while an activity runs. Turning it on starts the default or last activity; off stops it |
| **Picture ready** (binary sensor) | On when the activity is active and the picture is up |
| **Problem sensors** (binary sensors) | One per Watchdog and Monitoring problem |
| **Scene per activity** | Activating it starts that activity |

Actions for automations and wall buttons:

| Action | What it does |
|---|---|
| `easy_av_control.start_activity` | Start an activity of a room |
| `easy_av_control.stop_activity` | Stop the running activity |
| `easy_av_control.toggle_activity` | Stop if something runs, otherwise start |
| `easy_av_control.send_command` | Send a button (volume up, OK, channel up, one of yours) to the device the running activity uses for it |
| `easy_av_control.reload` | Reload the configuration |
| `easy_av_control.monitor_action` and `easy_av_control.problem_action` | Answer a Monitoring or Watchdog problem; the notification buttons use them |

Entity and action fields are listed in Home Assistant under **Developer tools → Actions**; the details are in the [reference](docs/REFERENCE.md#entities).

---

## Installation

### Install via HACS

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ltek&repository=easy-av-control&category=integration)

1. Click the button above, **or** open **HACS → ⋮ → Custom repositories** and add `https://github.com/Ltek/easy-av-control` as type **Integration**
2. Find **Easy AV Control (Ltek)** and click **Download**
3. **Restart** Home Assistant
4. **Settings → Devices & services → Add integration → Easy AV Control**
5. Open **Easy AV Control** in the sidebar (administrators only); **Quick Start** takes it from there: add a room, let it find the devices, add an activity, save

### Manual

Copy `custom_components/easy_av_control` into `/config/custom_components/` and restart Home Assistant. The card and panel are included.

---

## Documentation

| Document | What's in it |
|---|---|
| [docs/HARMONY.md](docs/HARMONY.md) | Coming from a Harmony remote: what maps to what, Started by, Harmony Hub as a device |
| [docs/REFERENCE.md](docs/REFERENCE.md) | Every setting, for the rare case you need it |
| [ACTIVITY_FLOW.md](ACTIVITY_FLOW.md) | How the Flow is computed |
| [SMART_SWITCHING.md](SMART_SWITCHING.md) | What stays on and what is switched when you change activity |
| [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) | Tests, building the card and panel, the screenshots |
| [CHANGELOG.md](CHANGELOG.md) | Every build |

---

## Troubleshooting

**The panel or the card looks old after an update**
- Restart Home Assistant, then hard-reload the browser (Ctrl+Shift+R / Cmd+Shift+R).

**A device is not ready in time**
- Open the activity's Flow and edit the device's wait: raise its timeout. **Reports → Devices** shows how long it usually takes.

**A start stops with a warning that a device offers no option**
- A Harmony Hub that has lost its activities offers only `power_off`. Reload the Harmony integration.

**Picture ready never turns on**
- Check that a device counts: its page, **Device state → Counts for Picture ready**. A device without a picture check is left out.

**Settings → Repairs lists a missing entity**
- The entity was renamed or removed. Pick it again on the device's page.

**Logs**
- **Settings → Devices & services → Easy AV Control → ⋮ → Enable debug logging**. Every step, wait and reload is logged with its room.

Report problems at [Ltek/easy-av-control issues](https://github.com/Ltek/easy-av-control/issues). **Reports → Export** gives the run with its trace.

---

## Development

Tests, building the card and panel and taking the screenshots are in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

---

## License

MIT, see [LICENSE](LICENSE). Easy AV Control started from [AV Scenes](https://github.com/mkshb/hass-av-scenes) by mkshb (MIT) and has been extended since; the original copyright notice is kept in the license.

### Credits

Started from AV Scenes by mkshb. Thank you.
