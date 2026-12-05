# Sanitana Eden

[![GitHub Release][releases-shield]][releases]
[![License][license-shield]](LICENSE)
[![HACS][hacs-shield]][hacs]

Home Assistant integration for the **Sanitana Eden** steam shower. It talks to the
shower's Wi-Fi module locally (no cloud) and receives state changes as they happen
(`local_push`).

## Entities

| Platform | Entity | Description |
| -- | -- | -- |
| `climate` | Steam generator | Start/stop the steam program and set the target temperature (35-50 °C). Shows the current steam temperature. |
| `light` | Shower light | RGB light with brightness. |
| `switch` | Radio, Bluetooth | Turn the built-in radio and Bluetooth audio on and off. |
| `number` | Radio frequency, Radio volume, Steam duration | Radio tuning (87.5-108 MHz), volume (0-63) and the duration (10-30 min) of the next steam program. |
| `sensor` | Steam remaining, Steam temperature | Progress of the running steam program and the current steam temperature. |

The steam target temperature and duration are used when the steam program is
started; changing them while steam is running does not alter the running program.

## Requirements

- Home Assistant 2026.10 or newer.
- Home Assistant must reach the shower on **TCP port 2000** (control) and
  **UDP port 48899** (used once during setup and reconfigure to read the
  shower's MAC addresses and port). Both are on the shower's own WiFi module;
  nothing goes through the internet.
- Give the shower a fixed IP address or a DHCP reservation.

## Installation

### HACS (recommended)

1. In HACS, open the menu, choose **Custom repositories**, add
   `https://github.com/jochenvg/ha-custom-sanitana-eden` as type **Integration**.
2. Install **Sanitana Eden** and restart Home Assistant.

### Manual

Copy `custom_components/sanitana_eden` into your Home Assistant `custom_components`
folder and restart.

## Setup

**Settings → Devices & services → Add integration → Sanitana Eden**, then enter a
name and the IP address or hostname of the shower. Give the shower a fixed IP
address or DHCP reservation; if it ever changes, use **Reconfigure** on the
integration entry (or re-add it, which updates the existing entry).
See [Troubleshooting](#troubleshooting) if entities stay unavailable.

Diagnostics can be downloaded from the device page; the host and MAC addresses are redacted.

## Example

A script that starts a 20-minute steam session at 45 °C with a warm light.
Set the temperature and duration *before* turning the steam on: they only apply
when a program starts.

```yaml
sequence:
  - action: number.set_value
    target:
      entity_id: number.sanitana_eden_steam_duration
    data:
      value: 20
  - action: climate.set_temperature
    target:
      entity_id: climate.sanitana_eden
    data:
      temperature: 45
  - action: climate.set_hvac_mode
    target:
      entity_id: climate.sanitana_eden
    data:
      hvac_mode: heat
  - action: light.turn_on
    target:
      entity_id: light.sanitana_eden
    data:
      rgb_color: [255, 140, 60]
      brightness: 180
```

Your entity IDs may differ if you named the device something other than
"Sanitana Eden".

## Known limitations

- **Steam temperature and duration are not stored on the shower.** Home
  Assistant keeps them in memory, so they reset to 35 °C and 10 minutes after a
  restart, and changing them does not affect a program that is already running.
- **No separate brightness.** The shower only has red, green and blue levels;
  brightness is derived from the brightest channel.
- **State updates every 2 seconds.** After a command, the entity shows the new
  state once the shower next reports it.
- Only one connection at a time is expected; other apps talking to the shower
  at the same time may interfere.

## Troubleshooting

**All entities are unavailable.** Home Assistant is not connected to the shower.
Check that the shower is powered and on WiFi, and that its IP address hasn't
changed. The integration retries every 30 seconds. If the address changed, open
**Settings → Devices & services → Sanitana Eden → ⋮ → Reconfigure** and enter
the new one.

**The shower lost power and stays unavailable.** After a power loss the
shower's WiFi module can fall back to running only its own WiFi network, so
Home Assistant can't reach it. Join a laptop to the shower's network and run
the library's rejoin tool (see
[Rejoining the home WiFi](https://github.com/jochenvg/aio_sanitana_eden#rejoining-the-home-wifi)):

```
python examples/configure_wifi.py status
python examples/configure_wifi.py join --credentials wifi.txt
```

Run `status` first and keep its output: it shows whether the module kept its
settings or was reset, which tells us how to stop this from happening.

**"Failed to connect" during setup or reconfigure.** The UDP port 48899 query
got no complete answer. Check the IP address, and that no firewall or VLAN rule
blocks UDP between Home Assistant and the shower.

**"Could not send the command" when using an entity.** The shower dropped off
the network after the entity last updated; see the first point.

**Debug logging.** On the integration page choose **Enable debug logging**,
reproduce the problem, then **Disable debug logging** to download the log.
Alternatively add to `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.sanitana_eden: debug
    aio_sanitana_eden: debug
```

The library logs every frame sent (`=>`) and received (`<=`).

**Diagnostics.** On the device page, **Download diagnostics** gives the
configuration (host and MAC addresses redacted), connection status and the raw
state fields. Attach it to bug reports.

## Removing the integration

1. **Settings → Devices & services → Sanitana Eden → ⋮ → Delete.**
2. If installed through HACS / the Marketplace, remove it there too; otherwise
   delete `custom_components/sanitana_eden`.
3. Restart Home Assistant.

## Development

```bash
scripts/setup   # install requirements (Python 3.14)
scripts/lint
scripts/test
scripts/develop # run a Home Assistant instance with this integration
```

The device protocol is implemented in the separate
[`aio_sanitana_eden`](https://github.com/jochenvg/aio_sanitana_eden) library.
See [CONTRIBUTING.md](CONTRIBUTING.md).

[releases-shield]: https://img.shields.io/github/release/jochenvg/ha-custom-sanitana-eden.svg?style=for-the-badge
[releases]: https://github.com/jochenvg/ha-custom-sanitana-eden/releases
[license-shield]: https://img.shields.io/github/license/jochenvg/ha-custom-sanitana-eden.svg?style=for-the-badge
[hacs-shield]: https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge
[hacs]: https://hacs.xyz
