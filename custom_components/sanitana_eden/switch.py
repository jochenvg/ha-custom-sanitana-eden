"""Switch platform for sanitana_eden."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from aio_sanitana_eden import SanitanaEden
from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SanitanaEdenConfigEntry, SanitanaEdenCoordinator
from .entity import SanitanaEdenEntity

PARALLEL_UPDATES = 1


@dataclass(kw_only=True, frozen=True)
class SanitanaEdenSwitchEntityDescription(SwitchEntityDescription):
    """Describes a Sanitana Eden switch."""

    value_fn: Callable[[SanitanaEden], bool]
    turn_on_fn: Callable[[SanitanaEden], Awaitable[None]]
    turn_off_fn: Callable[[SanitanaEden], Awaitable[None]]


ENTITY_DESCRIPTIONS = (
    SanitanaEdenSwitchEntityDescription(
        key="radio",
        translation_key="radio",
        value_fn=lambda device: device.radio.is_on,
        turn_on_fn=lambda device: device.radio.async_turn_on(),
        turn_off_fn=lambda device: device.radio.async_turn_off(),
    ),
    SanitanaEdenSwitchEntityDescription(
        key="bluetooth",
        translation_key="bluetooth",
        value_fn=lambda device: device.bluetooth.is_on,
        turn_on_fn=lambda device: device.bluetooth.async_turn_on(),
        turn_off_fn=lambda device: device.bluetooth.async_turn_off(),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SanitanaEdenConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up switch platform."""
    async_add_entities(
        SanitanaEdenSwitchEntity(entry.runtime_data, description)
        for description in ENTITY_DESCRIPTIONS
    )


class SanitanaEdenSwitchEntity(SanitanaEdenEntity, SwitchEntity):
    """Switch for a Sanitana Eden function."""

    entity_description: SanitanaEdenSwitchEntityDescription

    def __init__(
        self,
        coordinator: SanitanaEdenCoordinator,
        entity_description: SanitanaEdenSwitchEntityDescription,
    ) -> None:
        """Initialize the switch."""
        super().__init__(coordinator, entity_description)

    @property
    def is_on(self) -> bool:
        """Return True if the function is on."""
        return self.entity_description.value_fn(self.coordinator.device)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on."""
        await self._async_send(
            self.entity_description.turn_on_fn(self.coordinator.device)
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off."""
        await self._async_send(
            self.entity_description.turn_off_fn(self.coordinator.device)
        )
