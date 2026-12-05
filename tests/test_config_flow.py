"""Config flow tests."""

from aio_sanitana_eden import DeviceConnectionError
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.sanitana_eden.const import DOMAIN

from .conftest import INFO

USER_INPUT = {CONF_NAME: "Shower", CONF_HOST: "192.0.2.10"}


async def test_user_flow(hass: HomeAssistant, mock_get_info, device) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Shower"
    assert result["data"][CONF_HOST] == "192.0.2.10"
    assert result["data"]["port"] == 2000
    assert result["result"].unique_id == "ac:cf:23:aa:bb:cc"
    assert result["result"].version == 1


async def test_user_flow_errors_then_recovers(
    hass: HomeAssistant, mock_get_info, device
) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    for exc, error in (
        (DeviceConnectionError, "cannot_connect"),
        (RuntimeError, "unknown"),
    ):
        mock_get_info.side_effect = exc
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], USER_INPUT
        )
        assert result["type"] is FlowResultType.FORM
        assert result["errors"] == {"base": error}
    mock_get_info.side_effect = None
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_incomplete_info_is_cannot_connect(
    hass: HomeAssistant, mock_get_info
) -> None:
    mock_get_info.return_value = type(INFO)(mac_ap=None)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["errors"] == {"base": "cannot_connect"}


async def test_duplicate_updates_host(
    hass, mock_get_info, config_entry, device
) -> None:
    config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_NAME: "Other", CONF_HOST: "192.0.2.99"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert config_entry.data[CONF_HOST] == "192.0.2.99"


async def test_reconfigure(hass, mock_get_info, config_entry, device) -> None:
    config_entry.add_to_hass(hass)
    result = await config_entry.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: "192.0.2.50"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert config_entry.data[CONF_HOST] == "192.0.2.50"


async def test_reconfigure_wrong_device(
    hass, mock_get_info, config_entry, device
) -> None:
    config_entry.add_to_hass(hass)
    mock_get_info.return_value = type(INFO)(
        mac_ap="11:22:33:44:55:66", mac_sta="11:22:33:44:55:67", port=2000
    )
    result = await config_entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: "192.0.2.50"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "wrong_device"
    assert config_entry.data[CONF_HOST] == "192.0.2.10"


async def test_reconfigure_cannot_connect(
    hass, mock_get_info, config_entry, device
) -> None:
    config_entry.add_to_hass(hass)
    mock_get_info.side_effect = DeviceConnectionError
    result = await config_entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: "192.0.2.50"}
    )
    assert result["errors"] == {"base": "cannot_connect"}
