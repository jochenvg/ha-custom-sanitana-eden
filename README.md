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

Diagnostics can be downloaded from the device page; the host and MAC addresses are redacted.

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
