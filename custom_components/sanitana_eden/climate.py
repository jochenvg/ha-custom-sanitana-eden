"""Climate platform for sanitana_eden (the steam generator)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityDescription,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SanitanaEdenConfigEntry, SanitanaEdenCoordinator
from .entity import SanitanaEdenEntity

PARALLEL_UPDATES = 1

# HA 2026.12 deprecated `temperature_unit`, `current_temperature` and
# `target_temperature` in favour of `native_*`. Support both until the minimum
# supported HA version is 2026.12 (then delete the aliases below).
_HAS_NATIVE = hasattr(ClimateEntity, "_attr_native_temperature_unit")

DESCRIPTION = ClimateEntityDescription(key="sanitana_eden", name=None)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SanitanaEdenConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up climate platform."""
    async_add_entities([SanitanaEdenClimateEntity(entry.runtime_data, DESCRIPTION)])


class SanitanaEdenClimateEntity(SanitanaEdenEntity, ClimateEntity):
    """The steam generator, modelled as a heater."""

    _bare_unique_id = True
    if _HAS_NATIVE:
        _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    else:
        _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_min_temp = 35.0
    _attr_max_temp = 50.0
    _attr_target_temperature_step = 1.0
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )

    def __init__(
        self,
        coordinator: SanitanaEdenCoordinator,
        entity_description: ClimateEntityDescription,
    ) -> None:
        """Initialize the climate entity."""
        super().__init__(coordinator, entity_description)
        self._steam = coordinator.device.steam

    @property
    def native_current_temperature(self) -> float | None:
        """Return the current steam temperature."""
        return self._steam.current_temperature

    @property
    def native_target_temperature(self) -> float | None:
        """Return the target temperature of the next steam program."""
        return self._steam.temperature

    if not _HAS_NATIVE:
        current_temperature = native_current_temperature
        target_temperature = native_target_temperature

    @property
    def hvac_mode(self) -> HVACMode:
        """Return the current mode."""
        return HVACMode.HEAT if self._steam.is_on else HVACMode.OFF

    @property
    def hvac_action(self) -> HVACAction:
        """Return the current action."""
        return HVACAction.HEATING if self._steam.is_on else HVACAction.OFF

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set the target temperature."""
        if (temperature := kwargs.get(ATTR_TEMPERATURE)) is not None:
            await self._steam.async_set_temperature(temperature)
            self.async_write_ha_state()

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Start or stop the steam program."""
        if hvac_mode == HVACMode.OFF and self._steam.is_on:
            await self._async_send(self._steam.async_turn_off())
        elif hvac_mode == HVACMode.HEAT and not self._steam.is_on:
            await self._async_send(self._steam.async_turn_on())
