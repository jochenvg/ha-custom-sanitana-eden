"""Config flow for Sanitana Eden."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

import voluptuous as vol
from aio_sanitana_eden import DeviceConnectionError, SanitanaEdenInfo, async_get_info
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.helpers.device_registry import format_mac

from .const import DOMAIN, LOGGER, NAME


async def _async_validate(host: str) -> SanitanaEdenInfo:
    """Fetch and validate the device info; raise DeviceConnectionError if unusable."""
    info = await async_get_info(host)
    if info.mac_ap is None or info.mac_sta is None or info.port is None:
        raise DeviceConnectionError("Incomplete device information")
    return info


class SanitanaEdenConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a Sanitana Eden config flow."""

    VERSION = 1
    MINOR_VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the step initiated by the user."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                info = await _async_validate(user_input[CONF_HOST])
            except DeviceConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(format_mac(info.mac_ap or ""))
                self._abort_if_unique_id_configured(
                    updates={CONF_HOST: user_input[CONF_HOST], **asdict(info)}
                )
                return self.async_create_entry(
                    title=user_input[CONF_NAME],
                    data={**asdict(info), **user_input},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {vol.Required(CONF_NAME): str, vol.Required(CONF_HOST): str}
                ),
                user_input or {CONF_NAME: NAME},
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the host of an existing entry."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                info = await _async_validate(user_input[CONF_HOST])
            except DeviceConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(format_mac(info.mac_ap or ""))
                self._abort_if_unique_id_mismatch(reason="wrong_device")
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates={CONF_HOST: user_input[CONF_HOST], **asdict(info)},
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema({vol.Required(CONF_HOST): str}),
                user_input or {CONF_HOST: entry.data[CONF_HOST]},
            ),
            errors=errors,
        )
