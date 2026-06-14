"""Test backports.functools cached_property."""
import pytest

from homeassistant.backports.functools import cached_property


def test_cached_property_basic() -> None:
    """Test basic cached_property functionality."""
    call_count = 0

    class MyClass:
        @cached_property
        def value(self) -> int:
            nonlocal call_count
            call_count += 1
            return 42

    obj = MyClass()
    assert obj.value == 42
    assert obj.value == 42
    assert call_count == 1


def test_cached_property_per_instance() -> None:
    """Test cached_property caches per instance."""

    class MyClass:
        def __init__(self, val: int) -> None:
            self._val = val

        @cached_property
        def value(self) -> int:
            return self._val

    a = MyClass(1)
    b = MyClass(2)
    assert a.value == 1
    assert b.value == 2


def test_cached_property_class_access() -> None:
    """Test accessing cached_property from the class returns the descriptor."""

    class MyClass:
        @cached_property
        def value(self) -> int:
            return 42

    descriptor = MyClass.value
    assert isinstance(descriptor, cached_property)


def test_cached_property_set_name_conflict() -> None:
    """Test __set_name__ raises on conflicting names."""
    prop = cached_property(lambda self: 42)
    prop.__set_name__(object, "name_a")

    with pytest.raises(TypeError, match="Cannot assign the same cached_property"):
        prop.__set_name__(object, "name_b")


def test_cached_property_no_set_name() -> None:
    """Test __get__ raises if __set_name__ was never called."""
    prop = cached_property(lambda self: 42)

    class MyClass:
        pass

    obj = MyClass()
    with pytest.raises(
        TypeError,
        match="Cannot use cached_property instance without calling __set_name__",
    ):
        prop.__get__(obj)


def test_cached_property_slots_no_dict() -> None:
    """Test cached_property raises on objects with __slots__ and no __dict__."""

    class MyClass:
        __slots__ = ()

    prop = cached_property(lambda self: 42)
    prop.__set_name__(MyClass, "value")

    obj = MyClass()
    with pytest.raises(TypeError, match="No '__dict__' attribute"):
        prop.__get__(obj)


def test_cached_property_preserves_docstring() -> None:
    """Test cached_property preserves the wrapped function's docstring."""

    class MyClass:
        @cached_property
        def value(self) -> int:
            """My docstring."""
            return 42

    assert MyClass.value.__doc__ == "My docstring."


def test_cached_property_class_getitem() -> None:
    """Test cached_property supports class subscription."""
    result = cached_property[int]
    assert result is not None
