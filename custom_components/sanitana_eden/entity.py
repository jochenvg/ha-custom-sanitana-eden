"""Base entity for sanitana_eden."""

from __future__ import annotations

from collections.abc import Awaitable

from aio_sanitana_eden import DeviceConnectionError
from homeassistant.const import CONF_NAME
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import (
    CONNECTION_NETWORK_MAC,
    DeviceInfo,
    format_mac,
)
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_MAC_AP, CONF_MAC_STA, DOMAIN, MANUFACTURER, MODEL
from .coordinator import SanitanaEdenCoordinator


class SanitanaEdenEntity(CoordinatorEntity[SanitanaEdenCoordinator]):
    """Base class for all Sanitana Eden entities."""

    _attr_has_entity_name = True
    # Keep unique IDs identical to earlier releases: the main light and climate
    # entities use the bare MAC, all others add the description key.
    _bare_unique_id = False

    def __init__(
        self,
        coordinator: SanitanaEdenCoordinator,
        entity_description: EntityDescription,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        entry = coordinator.config_entry
        unique_id = entry.unique_id
        if unique_id is not None and not self._bare_unique_id:
            unique_id = f"{unique_id}_{entity_description.key}"
        self._attr_unique_id = unique_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
            connections={
                (CONNECTION_NETWORK_MAC, format_mac(entry.data[CONF_MAC_AP])),
                (CONNECTION_NETWORK_MAC, format_mac(entry.data[CONF_MAC_STA])),
            },
            name=entry.data[CONF_NAME],
            manufacturer=MANUFACTURER,
            model=MODEL,
        )

    @property
    def available(self) -> bool:
        """Return True if the device is connected."""
        return super().available and self.coordinator.device.available

    async def _async_send(self, command: Awaitable[None]) -> None:
        """Await a device command, translating connection errors."""
        try:
            await command
        except DeviceConnectionError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="cannot_send"
            ) from err
