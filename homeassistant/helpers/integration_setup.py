"""Helpers for common integration setup and teardown patterns."""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    platforms: Iterable[Platform],
    domain: str,
) -> bool:
    """Unload a config entry and remove associated data from hass.data.

    This handles the common pattern of unloading platforms and cleaning up
    the domain data dictionary keyed by entry_id.
    """
    unload_ok = await hass.config_entries.async_unload_platforms(entry, platforms)
    if unload_ok:
        hass.data[domain].pop(entry.entry_id)
    return unload_ok


async def async_entry_reload_listener(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> None:
    """Reload a config entry when its options are updated.

    Use with ``entry.async_on_unload(entry.add_update_listener(...))``.
    """
    await hass.config_entries.async_reload(entry.entry_id)


def store_entry_data(
    hass: HomeAssistant,
    domain: str,
    entry: ConfigEntry,
    data: Any,
) -> None:
    """Store per-entry data under ``hass.data[domain][entry.entry_id]``.

    Creates the ``hass.data[domain]`` dict if it does not exist yet.
    """
    hass.data.setdefault(domain, {})[entry.entry_id] = data
