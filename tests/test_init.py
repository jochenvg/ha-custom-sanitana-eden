"""Setup, unload, migration, entities, services and diagnostics."""

import pytest
from aio_sanitana_eden import DeviceConnectionError, SanitanaEden
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import (
    ATTR_ENTITY_ID,
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.sanitana_eden.const import DOMAIN


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> SanitanaEden:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry.runtime_data.device


async def test_setup_and_unload(hass, config_entry, device) -> None:
    dev = await setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.LOADED
    dev.async_setup.assert_awaited_once()
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.NOT_LOADED
    dev.async_shutdown.assert_awaited_once()


async def test_migrate_version_zero(hass, config_entry, device) -> None:
    old = MockConfigEntry(
        domain=DOMAIN,
        title="Shower",
        unique_id=config_entry.unique_id,
        version=0,
        minor_version=1,
        data=config_entry.data,
    )
    await setup(hass, old)
    assert (old.version, old.minor_version) == (1, 1)


async def test_unique_ids_unchanged(hass, config_entry, device) -> None:
    """Unique IDs must match earlier releases so users keep their entities."""
    await setup(hass, config_entry)
    registry = er.async_get(hass)
    ids = {
        (e.domain, e.unique_id)
        for e in er.async_entries_for_config_entry(registry, config_entry.entry_id)
    }
    mac = "ac:cf:23:aa:bb:cc"
    assert ids == {
        ("climate", mac),
        ("light", mac),
        ("switch", f"{mac}_radio"),
        ("switch", f"{mac}_bluetooth"),
        ("number", f"{mac}_radio_frequency"),
        ("number", f"{mac}_radio_volume"),
        ("number", f"{mac}_steam_duration"),
        ("sensor", f"{mac}_steam_remaining"),
        ("sensor", f"{mac}_steam_temperature"),
    }


async def test_device_registry(hass, config_entry, device) -> None:
    await setup(hass, config_entry)
    dev = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, "ac:cf:23:aa:bb:cc"), config_entry.entry_id
    )
    assert dev is not None
    assert dev.name == "Shower"
    assert dev.manufacturer == "Sanitana"


async def test_states(hass, config_entry, device) -> None:
    await setup(hass, config_entry)
    assert hass.states.get("switch.shower_radio").state == STATE_ON
    assert hass.states.get("switch.shower_bluetooth").state == STATE_OFF
    assert hass.states.get("light.shower").state == STATE_ON
    assert float(hass.states.get("number.shower_radio_frequency").state) == 98.1
    assert float(hass.states.get("sensor.shower_steam_remaining").state) == 50
    assert float(hass.states.get("sensor.shower_steam_temperature").state) == 40
    assert hass.states.get("climate.shower").state == "heat"


async def test_push_update_and_unavailable(hass, config_entry, device) -> None:
    dev = await setup(hass, config_entry)
    dev._setattr_if_changed("_available", False)
    dev._update_listeners()
    await hass.async_block_till_done()
    assert hass.states.get("switch.shower_radio").state == STATE_UNAVAILABLE


async def test_commands(hass, config_entry, device) -> None:
    dev = await setup(hass, config_entry)
    await hass.services.async_call(
        "switch", "turn_off", {ATTR_ENTITY_ID: "switch.shower_radio"}, blocking=True
    )
    dev._write.assert_awaited_with(b"j", 0, 9810, 12)
    await hass.services.async_call(
        "light", "turn_off", {ATTR_ENTITY_ID: "light.shower"}, blocking=True
    )
    dev._write.assert_awaited_with(b"m", 0, 0, 0)
    await hass.services.async_call(
        "number",
        "set_value",
        {ATTR_ENTITY_ID: "number.shower_radio_frequency", "value": 98.1},
        blocking=True,
    )
    dev._write.assert_awaited_with(b"j", 1, 9810, 12)
    await hass.services.async_call(
        "climate",
        "set_temperature",
        {ATTR_ENTITY_ID: "climate.shower", "temperature": 45},
        blocking=True,
    )
    # The attribute name differs between HA versions; check the device instead.
    assert dev.steam.temperature == 45
    await hass.services.async_call(
        "climate",
        "set_hvac_mode",
        {ATTR_ENTITY_ID: "climate.shower", "hvac_mode": "off"},
        blocking=True,
    )
    dev._write.assert_awaited_with(b"n", 0, 0)


async def test_command_failure_is_ha_error(hass, config_entry, device) -> None:
    dev = await setup(hass, config_entry)
    dev._write.side_effect = DeviceConnectionError
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            "switch",
            "turn_on",
            {ATTR_ENTITY_ID: "switch.shower_bluetooth"},
            blocking=True,
        )


async def test_diagnostics(hass, hass_client, config_entry, device) -> None:
    from homeassistant.components.diagnostics import REDACTED

    from custom_components.sanitana_eden.diagnostics import (
        async_get_config_entry_diagnostics,
    )

    await setup(hass, config_entry)
    result = await async_get_config_entry_diagnostics(hass, config_entry)
    assert result["entry"]["host"] == REDACTED
    assert result["entry"]["mac_ap"] == REDACTED
    assert result["state"]["radio_frequency"] == 9810
