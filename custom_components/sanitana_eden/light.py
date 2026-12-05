"""Light platform for sanitana_eden."""

from __future__ import annotations

from typing import Any

from homeassistant.components.light import (
    ColorMode,
    LightEntity,
    LightEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SanitanaEdenConfigEntry
from .entity import SanitanaEdenEntity

PARALLEL_UPDATES = 1

DESCRIPTION = LightEntityDescription(key="sanitana_eden", name=None)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SanitanaEdenConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up light platform."""
    async_add_entities([SanitanaEdenLightEntity(entry.runtime_data, DESCRIPTION)])


class SanitanaEdenLightEntity(SanitanaEdenEntity, LightEntity):
    """The RGB shower light."""

    _bare_unique_id = True
    _attr_supported_color_modes = {ColorMode.RGB}
    _attr_color_mode = ColorMode.RGB

    @property
    def is_on(self) -> bool:
        """Return True if the light is on."""
        return self.coordinator.device.light.is_on

    @property
    def brightness(self) -> int:
        """Return the brightness (0..255)."""
        return self.coordinator.device.light.brightness

    @property
    def rgb_color(self) -> tuple[int, int, int]:
        """Return the RGB colour."""
        return self.coordinator.device.light.rgb_color

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the light on."""
        await self._async_send(self.coordinator.device.light.async_turn_on(**kwargs))

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the light off."""
        await self._async_send(self.coordinator.device.light.async_turn_off(**kwargs))
