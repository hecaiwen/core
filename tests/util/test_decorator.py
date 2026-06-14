"""Test decorator utilities."""
from homeassistant.util.decorator import Registry


def test_registry_register() -> None:
    """Test registering items in a Registry."""
    registry: Registry[str, type] = Registry()

    @registry.register("test_key")
    def my_func() -> str:
        return "hello"

    assert "test_key" in registry
    assert registry["test_key"] is my_func


def test_registry_register_multiple() -> None:
    """Test registering multiple items."""
    registry: Registry[str, type] = Registry()

    @registry.register("first")
    def func_a() -> None:
        pass

    @registry.register("second")
    def func_b() -> None:
        pass

    assert len(registry) == 2
    assert registry["first"] is func_a
    assert registry["second"] is func_b


def test_registry_overwrite() -> None:
    """Test overwriting a registered item."""
    registry: Registry[str, type] = Registry()

    @registry.register("key")
    def original() -> None:
        pass

    @registry.register("key")
    def replacement() -> None:
        pass

    assert registry["key"] is replacement


def test_registry_is_dict() -> None:
    """Test that Registry behaves as a dict."""
    registry: Registry[str, type] = Registry()

    @registry.register("func")
    def my_func() -> None:
        pass

    assert list(registry.keys()) == ["func"]
    assert list(registry.values()) == [my_func]
    assert list(registry.items()) == [("func", my_func)]


def test_registry_register_returns_original() -> None:
    """Test that register returns the original function unchanged."""
    registry: Registry[str, type] = Registry()

    def my_func() -> str:
        return "test"

    result = registry.register("key")(my_func)
    assert result is my_func
    assert result() == "test"
