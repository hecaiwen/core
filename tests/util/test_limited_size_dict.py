"""Test LimitedSizeDict."""
from homeassistant.util.limited_size_dict import LimitedSizeDict


def test_limited_size_dict_basic() -> None:
    """Test basic operations of LimitedSizeDict."""
    d: LimitedSizeDict[str, int] = LimitedSizeDict(size_limit=3)
    d["a"] = 1
    d["b"] = 2
    d["c"] = 3
    assert len(d) == 3
    assert list(d.keys()) == ["a", "b", "c"]


def test_limited_size_dict_eviction() -> None:
    """Test that oldest items are evicted when size limit is exceeded."""
    d: LimitedSizeDict[str, int] = LimitedSizeDict(size_limit=2)
    d["a"] = 1
    d["b"] = 2
    d["c"] = 3
    assert len(d) == 2
    assert "a" not in d
    assert d["b"] == 2
    assert d["c"] == 3


def test_limited_size_dict_no_limit() -> None:
    """Test LimitedSizeDict without a size limit."""
    d: LimitedSizeDict[str, int] = LimitedSizeDict()
    for i in range(100):
        d[str(i)] = i
    assert len(d) == 100


def test_limited_size_dict_init_with_data() -> None:
    """Test LimitedSizeDict initialized with data exceeding limit."""
    d: LimitedSizeDict[str, int] = LimitedSizeDict(
        {"a": 1, "b": 2, "c": 3}, size_limit=2
    )
    assert len(d) == 2


def test_limited_size_dict_update_existing_key() -> None:
    """Test updating an existing key does not evict."""
    d: LimitedSizeDict[str, int] = LimitedSizeDict(size_limit=2)
    d["a"] = 1
    d["b"] = 2
    d["a"] = 10
    assert len(d) == 2
    assert d["a"] == 10
    assert d["b"] == 2


def test_limited_size_dict_size_limit_one() -> None:
    """Test LimitedSizeDict with size limit of 1."""
    d: LimitedSizeDict[str, int] = LimitedSizeDict(size_limit=1)
    d["a"] = 1
    assert d["a"] == 1
    d["b"] = 2
    assert len(d) == 1
    assert "a" not in d
    assert d["b"] == 2


def test_limited_size_dict_fifo_order() -> None:
    """Test FIFO eviction order."""
    d: LimitedSizeDict[str, int] = LimitedSizeDict(size_limit=3)
    d["a"] = 1
    d["b"] = 2
    d["c"] = 3
    d["d"] = 4
    d["e"] = 5
    assert list(d.keys()) == ["c", "d", "e"]
