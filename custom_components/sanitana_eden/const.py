"""Constants for sanitana_eden."""

from logging import Logger, getLogger
from typing import Final

LOGGER: Logger = getLogger(__package__)

NAME: Final = "Sanitana Eden"
DOMAIN: Final = "sanitana_eden"
MANUFACTURER: Final = "Sanitana"
MODEL: Final = "Eden"

CONF_MAC_AP: Final = "mac_ap"
CONF_MAC_STA: Final = "mac_sta"
