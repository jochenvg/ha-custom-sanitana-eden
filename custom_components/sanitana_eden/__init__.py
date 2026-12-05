"""Custom integration to integrate sanitana_eden with Home Assistant.

For more details about this integration, please refer to
https://github.com/jochenvg/ha-custom-sanitana-eden
"""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import SanitanaEdenConfigEntry, SanitanaEdenCoordinator

PLATFORMS: list[Platform] = [
    Platform.CLIMATE,
    Platform.LIGHT,
    Platform.NUMBER,
    Platform.SENSOR,
    Platform.SWITCH,
]


async def async_migrate_entry(
    hass: HomeAssistant, entry: SanitanaEdenConfigEntry
) -> bool:
    """Migrate old entries (version 0.1 -> 1.1; the data layout is unchanged)."""
    if entry.version == 0:
        hass.config_entries.async_update_entry(entry, version=1, minor_version=1)
    return True


async def async_setup_entry(
    hass: HomeAssistant, entry: SanitanaEdenConfigEntry
) -> bool:
    """Set up this integration using the UI."""
    coordinator = SanitanaEdenCoordinator(hass, entry)
    await coordinator.async_setup()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: SanitanaEdenConfigEntry
) -> bool:
    """Unload a config entry (the coordinator shuts itself down)."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
