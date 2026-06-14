"""Test block_async_io module."""
from http.client import HTTPConnection
import time

from homeassistant.block_async_io import enable


def test_enable_patches_http_connection() -> None:
    """Test that enable() patches HTTPConnection.putrequest."""
    original_putrequest = HTTPConnection.putrequest
    original_sleep = time.sleep

    try:
        enable()
        assert HTTPConnection.putrequest is not original_putrequest
        assert time.sleep is not original_sleep
    finally:
        HTTPConnection.putrequest = original_putrequest  # type: ignore[method-assign]
        time.sleep = original_sleep
