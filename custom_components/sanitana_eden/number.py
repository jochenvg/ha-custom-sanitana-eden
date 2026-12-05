"""Number platform for sanitana_eden."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from aio_sanitana_eden import SanitanaEden
from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.const import UnitOfFrequency, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SanitanaEdenConfigEntry, SanitanaEdenCoordinator
from .entity import SanitanaEdenEntity

PARALLEL_UPDATES = 1


@dataclass(kw_only=True, frozen=True)
class SanitanaEdenNumberEntityDescription(NumberEntityDescription):
    """Describes a Sanitana Eden number."""

    value_fn: Callable[[SanitanaEden], float]
    set_fn: Callable[[SanitanaEden, float], Awaitable[None]]


ENTITY_DESCRIPTIONS = (
    SanitanaEdenNumberEntityDescription(
        key="radio_frequency",
        translation_key="radio_frequency",
        value_fn=lambda device: device.radio.frequency,
        set_fn=lambda device, value: device.radio.async_set_frequency(value),
        native_max_value=108.0,
        native_min_value=87.5,
        native_step=0.01,
        native_unit_of_measurement=UnitOfFrequency.MEGAHERTZ,
        device_class=NumberDeviceClass.FREQUENCY,
        mode=NumberMode.BOX,
    ),
    SanitanaEdenNumberEntityDescription(
        key="radio_volume",
        translation_key="radio_volume",
        value_fn=lambda device: device.radio.volume,
        set_fn=lambda device, value: device.radio.async_set_volume(value),
        native_max_value=63.0,
        native_min_value=0.0,
        native_step=1.0,
    ),
    SanitanaEdenNumberEntityDescription(
        key="steam_duration",
        translation_key="steam_duration",
        value_fn=lambda device: device.steam.duration,
        set_fn=lambda device, value: device.steam.async_set_duration(value),
        native_max_value=30.0,
        native_min_value=10.0,
        native_step=1.0,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        device_class=NumberDeviceClass.DURATION,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SanitanaEdenConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up number platform."""
    async_add_entities(
        SanitanaEdenNumberEntity(entry.runtime_data, description)
        for description in ENTITY_DESCRIPTIONS
    )


class SanitanaEdenNumberEntity(SanitanaEdenEntity, NumberEntity):
    """Number for a Sanitana Eden setting."""

    entity_description: SanitanaEdenNumberEntityDescription

    def __init__(
        self,
        coordinator: SanitanaEdenCoordinator,
        entity_description: SanitanaEdenNumberEntityDescription,
    ) -> None:
        """Initialize the number."""
        super().__init__(coordinator, entity_description)

    @property
    def native_value(self) -> float:
        """Return the current value."""
        return self.entity_description.value_fn(self.coordinator.device)

    async def async_set_native_value(self, value: float) -> None:
        """Set the value."""
        await self._async_send(
            self.entity_description.set_fn(self.coordinator.device, value)
        )
        self.async_write_ha_state()
