"""Test to verify that Home Assistant exceptions work."""
from __future__ import annotations

import pytest

from homeassistant.exceptions import (
    ConditionErrorContainer,
    ConditionErrorIndex,
    ConditionErrorMessage,
    ConfigEntryAuthFailed,
    ConfigEntryError,
    ConfigEntryNotReady,
    DependencyError,
    HomeAssistantError,
    IntegrationError,
    InvalidEntityFormatError,
    InvalidStateError,
    MaxLengthExceeded,
    NoEntitySpecifiedError,
    PlatformNotReady,
    ServiceNotFound,
    TemplateError,
    Unauthorized,
    UnknownUser,
)


def test_conditionerror_format() -> None:
    """Test ConditionError stringifiers."""
    error1 = ConditionErrorMessage("test", "A test error")
    assert str(error1) == "In 'test' condition: A test error"

    error2 = ConditionErrorMessage("test", "Another error")
    assert str(error2) == "In 'test' condition: Another error"

    error_pos1 = ConditionErrorIndex("box", index=0, total=2, error=error1)
    assert (
        str(error_pos1)
        == """In 'box' (item 1 of 2):
  In 'test' condition: A test error"""
    )

    error_pos2 = ConditionErrorIndex("box", index=1, total=2, error=error2)
    assert (
        str(error_pos2)
        == """In 'box' (item 2 of 2):
  In 'test' condition: Another error"""
    )

    error_container1 = ConditionErrorContainer("box", errors=[error_pos1, error_pos2])
    assert (
        str(error_container1)
        == """In 'box' (item 1 of 2):
  In 'test' condition: A test error
In 'box' (item 2 of 2):
  In 'test' condition: Another error"""
    )

    error_pos3 = ConditionErrorIndex("box", index=0, total=1, error=error1)
    assert (
        str(error_pos3)
        == """In 'box':
  In 'test' condition: A test error"""
    )


@pytest.mark.parametrize(
    ("arg", "expected"),
    [
        ("message", "message"),
        (Exception("message"), "Exception: message"),
    ],
)
def test_template_message(arg: str | Exception, expected: str) -> None:
    """Ensure we can create TemplateError."""
    template_error = TemplateError(arg)
    assert str(template_error) == expected


def test_homeassistant_error() -> None:
    """Test HomeAssistantError is an Exception."""
    err = HomeAssistantError("something broke")
    assert isinstance(err, Exception)
    assert str(err) == "something broke"


def test_invalid_entity_format_error() -> None:
    """Test InvalidEntityFormatError."""
    err = InvalidEntityFormatError("bad format")
    assert isinstance(err, HomeAssistantError)


def test_no_entity_specified_error() -> None:
    """Test NoEntitySpecifiedError."""
    err = NoEntitySpecifiedError()
    assert isinstance(err, HomeAssistantError)


def test_invalid_state_error() -> None:
    """Test InvalidStateError."""
    err = InvalidStateError("invalid")
    assert isinstance(err, HomeAssistantError)


def test_integration_error_with_message() -> None:
    """Test IntegrationError str with a direct message."""
    err = IntegrationError("setup failed")
    assert str(err) == "setup failed"


def test_integration_error_with_cause() -> None:
    """Test IntegrationError str falls back to __cause__."""
    cause = ValueError("root cause")
    err = IntegrationError()
    err.__cause__ = cause
    assert str(err) == "root cause"


def test_platform_not_ready() -> None:
    """Test PlatformNotReady."""
    err = PlatformNotReady("not ready yet")
    assert isinstance(err, IntegrationError)
    assert str(err) == "not ready yet"


def test_config_entry_error() -> None:
    """Test ConfigEntryError."""
    err = ConfigEntryError("config failed")
    assert isinstance(err, IntegrationError)


def test_config_entry_not_ready() -> None:
    """Test ConfigEntryNotReady."""
    err = ConfigEntryNotReady("try again")
    assert isinstance(err, IntegrationError)


def test_config_entry_auth_failed() -> None:
    """Test ConfigEntryAuthFailed."""
    err = ConfigEntryAuthFailed("bad creds")
    assert isinstance(err, IntegrationError)


def test_unauthorized_basic() -> None:
    """Test Unauthorized with minimal arguments."""
    err = Unauthorized()
    assert isinstance(err, HomeAssistantError)
    assert err.user_id is None
    assert err.entity_id is None
    assert err.config_entry_id is None
    assert err.perm_category is None
    assert err.permission is None


def test_unauthorized_with_user_id() -> None:
    """Test Unauthorized with explicit user_id."""
    err = Unauthorized(
        user_id="user123",
        entity_id="light.living_room",
        perm_category="entities",
        permission="control",
    )
    assert err.user_id == "user123"
    assert err.entity_id == "light.living_room"
    assert err.perm_category == "entities"
    assert err.permission == "control"


def test_unknown_user() -> None:
    """Test UnknownUser is a subclass of Unauthorized."""
    err = UnknownUser()
    assert isinstance(err, Unauthorized)
    assert isinstance(err, HomeAssistantError)


def test_service_not_found() -> None:
    """Test ServiceNotFound attributes and str."""
    err = ServiceNotFound("light", "turn_on")
    assert err.domain == "light"
    assert err.service == "turn_on"
    assert str(err) == "Unable to find service light.turn_on"


def test_max_length_exceeded() -> None:
    """Test MaxLengthExceeded attributes."""
    err = MaxLengthExceeded("long_value", "name", 255)
    assert err.value == "long_value"
    assert err.property_name == "name"
    assert err.max_length == 255
    assert isinstance(err, HomeAssistantError)


def test_dependency_error() -> None:
    """Test DependencyError attributes."""
    err = DependencyError(["dep_a", "dep_b"])
    assert err.failed_dependencies == ["dep_a", "dep_b"]
    assert isinstance(err, HomeAssistantError)
