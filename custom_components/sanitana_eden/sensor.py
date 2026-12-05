"""Sensor platform for sanitana_eden."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from aio_sanitana_eden import SanitanaEden
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SanitanaEdenConfigEntry, SanitanaEdenCoordinator
from .entity import SanitanaEdenEntity

PARALLEL_UPDATES = 0


@dataclass(kw_only=True, frozen=True)
class SanitanaEdenSensorEntityDescription(SensorEntityDescription):
    """Describes a Sanitana Eden sensor."""

    value_fn: Callable[[SanitanaEden], float]


ENTITY_DESCRIPTIONS = (
    SanitanaEdenSensorEntityDescription(
        key="steam_remaining",
        translation_key="steam_remaining",
        value_fn=lambda device: device.steam.remaining * 100.0,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
    ),
    SanitanaEdenSensorEntityDescription(
        key="steam_temperature",
        translation_key="steam_temperature",
        value_fn=lambda device: device.steam.current_temperature,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SanitanaEdenConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensor platform."""
    async_add_entities(
        SanitanaEdenSensorEntity(entry.runtime_data, description)
        for description in ENTITY_DESCRIPTIONS
    )


class SanitanaEdenSensorEntity(SanitanaEdenEntity, SensorEntity):
    """Sensor for a Sanitana Eden measurement."""

    entity_description: SanitanaEdenSensorEntityDescription

    def __init__(
        self,
        coordinator: SanitanaEdenCoordinator,
        entity_description: SanitanaEdenSensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entity_description)

    @property
    def native_value(self) -> float:
        """Return the measured value."""
        return self.entity_description.value_fn(self.coordinator.device)
