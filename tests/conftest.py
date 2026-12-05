"""Fixtures for sanitana_eden tests."""

from collections.abc import Generator
from unittest.mock import AsyncMock, patch

import pytest
from aio_sanitana_eden import SanitanaEden, SanitanaEdenInfo, SanitanaEdenState
from homeassistant.const import CONF_HOST, CONF_NAME
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.sanitana_eden.const import DOMAIN

MAC_AP = "AC:CF:23:AA:BB:CC"
MAC_STA = "AC:CF:23:AA:BB:CD"
INFO = SanitanaEdenInfo(
    mac_used=MAC_STA,
    model="HF-LPB100",
    protocol="TCP",
    mode="Server",
    port=2000,
    mac_ap=MAC_AP,
    mac_sta=MAC_STA,
)
STATE = SanitanaEdenState(
    radio_on=1,
    radio_frequency=9810,
    radio_volume=12,
    bluetooth_on=0,
    light_red=255,
    light_green=0,
    light_blue=0,
    steam_temperature=40,
    steam_remaining=512,
)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Allow loading custom_components in every test."""


@pytest.fixture
def mock_get_info() -> Generator[AsyncMock]:
    """Patch async_get_info in the config flow."""
    with patch(
        "custom_components.sanitana_eden.config_flow.async_get_info",
        return_value=INFO,
    ) as mock:
        yield mock


@pytest.fixture
def config_entry() -> MockConfigEntry:
    """Return a config entry as created by the config flow."""
    from dataclasses import asdict

    return MockConfigEntry(
        domain=DOMAIN,
        title="Shower",
        unique_id="ac:cf:23:aa:bb:cc",
        version=1,
        minor_version=1,
        data={**asdict(INFO), CONF_NAME: "Shower", CONF_HOST: "192.0.2.10"},
    )


@pytest.fixture
def device() -> Generator[SanitanaEden]:
    """A real SanitanaEden without network; commands are recorded."""
    created: list[SanitanaEden] = []
    real_init = SanitanaEden.__init__

    def init(self, *args, **kwargs):
        real_init(self, *args, **kwargs)
        self._state = STATE
        self._available = True
        self._write = AsyncMock()
        created.append(self)

    with (
        patch.object(SanitanaEden, "__init__", init),
        patch.object(SanitanaEden, "async_setup", AsyncMock()),
        patch.object(SanitanaEden, "async_shutdown", AsyncMock()),
    ):
        yield created  # type: ignore[misc]
