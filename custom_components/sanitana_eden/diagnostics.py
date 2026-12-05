"""Diagnostics support for sanitana_eden."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

from .const import CONF_MAC_AP, CONF_MAC_STA
from .coordinator import SanitanaEdenConfigEntry

TO_REDACT = {CONF_HOST, CONF_MAC_AP, CONF_MAC_STA, "mac_used"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: SanitanaEdenConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    device = entry.runtime_data.device
    return {
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "available": device.available,
        "state": device.state._asdict(),
    }
