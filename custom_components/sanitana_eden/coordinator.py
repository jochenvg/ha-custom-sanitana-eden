"""Coordinator for sanitana_eden.

The device pushes its state over a persistent TCP connection, so there is no
polling interval: the library calls back whenever the state changes.
"""

from __future__ import annotations

from collections.abc import Callable

from aio_sanitana_eden import SanitanaEden
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DOMAIN, LOGGER

type SanitanaEdenConfigEntry = ConfigEntry[SanitanaEdenCoordinator]


class SanitanaEdenCoordinator(DataUpdateCoordinator[None]):
    """Bridge between the push-style library and Home Assistant entities."""

    config_entry: SanitanaEdenConfigEntry

    def __init__(
        self, hass: HomeAssistant, config_entry: SanitanaEdenConfigEntry
    ) -> None:
        """Initialize."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=None,
        )
        self.device = SanitanaEden(
            config_entry.data[CONF_HOST], config_entry.data[CONF_PORT]
        )
        self._remove_listener: Callable[[], None] | None = None

    async def async_setup(self) -> None:
        """Start the connection to the device."""
        self._remove_listener = self.device.add_listener(self._handle_device_update)
        await self.device.async_setup()

    async def async_shutdown(self) -> None:
        """Stop the connection to the device (called when the entry unloads)."""
        if self._remove_listener is not None:
            self._remove_listener()
            self._remove_listener = None
        await self.device.async_shutdown()
        await super().async_shutdown()

    async def _async_update_data(self) -> None:
        """Nothing to poll; state is pushed by the device."""

    @property
    def available(self) -> bool:
        """Return True if the device is connected."""
        return self.device.available

    @callback
    def _handle_device_update(self) -> None:
        """Process a state change pushed by the device."""
        self.async_set_updated_data(None)
