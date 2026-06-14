"""Test helpers.trace module."""
from __future__ import annotations

import pytest

from homeassistant.helpers.trace import (
    StopReason,
    TraceElement,
    async_trace_path,
    script_execution_cv,
    script_execution_get,
    script_execution_set,
    trace_append_element,
    trace_clear,
    trace_cv,
    trace_get,
    trace_id_cv,
    trace_id_get,
    trace_id_set,
    trace_path,
    trace_path_get,
    trace_path_pop,
    trace_path_push,
    trace_path_stack_cv,
    trace_set_child_id,
    trace_set_result,
    trace_stack_cv,
    trace_stack_pop,
    trace_stack_push,
    trace_stack_top,
    trace_update_result,
    variables_cv,
)


@pytest.fixture(autouse=True)
def _reset_context_vars():
    """Reset all context vars before each test."""
    trace_cv.set(None)
    trace_stack_cv.set(None)
    trace_path_stack_cv.set(None)
    variables_cv.set(None)
    trace_id_cv.set(None)
    script_execution_cv.set(None)
    yield
    trace_cv.set(None)
    trace_stack_cv.set(None)
    trace_path_stack_cv.set(None)
    variables_cv.set(None)
    trace_id_cv.set(None)
    script_execution_cv.set(None)


class TestTraceElement:
    """Tests for the TraceElement class."""

    def test_init_with_none_variables(self) -> None:
        """Test TraceElement with None variables."""
        elem = TraceElement(None, "action/0")
        assert elem.path == "action/0"
        assert elem._variables == {}

    def test_init_with_variables(self) -> None:
        """Test TraceElement with variables."""
        elem = TraceElement({"x": 1, "y": 2}, "action/0")
        assert elem._variables == {"x": 1, "y": 2}

    def test_init_tracks_changed_variables(self) -> None:
        """Test TraceElement only records changed variables."""
        variables_cv.set({"x": 1, "y": 2})
        elem = TraceElement({"x": 1, "y": 3, "z": 4}, "action/0")
        assert elem._variables == {"y": 3, "z": 4}

    def test_repr(self) -> None:
        """Test __repr__ returns as_dict string."""
        elem = TraceElement(None, "action/0")
        assert repr(elem) == str(elem.as_dict())

    def test_set_child_id(self) -> None:
        """Test setting child trace id."""
        elem = TraceElement(None, "action/0")
        elem.set_child_id("script.test", "run_1")
        result = elem.as_dict()
        assert result["child_id"] == {
            "domain": "script",
            "item_id": "test",
            "run_id": "run_1",
        }

    def test_set_error(self) -> None:
        """Test setting error on TraceElement."""
        elem = TraceElement(None, "action/0")
        elem.set_error(ValueError("test error"))
        result = elem.as_dict()
        assert result["error"] == "test error"

    def test_set_result(self) -> None:
        """Test setting result on TraceElement."""
        elem = TraceElement(None, "action/0")
        elem.set_result(choice="yes", value=42)
        result = elem.as_dict()
        assert result["result"] == {"choice": "yes", "value": 42}

    def test_update_result(self) -> None:
        """Test updating result on TraceElement."""
        elem = TraceElement(None, "action/0")
        elem.set_result(a=1)
        elem.update_result(b=2)
        result = elem.as_dict()
        assert result["result"] == {"a": 1, "b": 2}

    def test_update_result_without_existing(self) -> None:
        """Test updating result when no result was previously set."""
        elem = TraceElement(None, "action/0")
        elem.update_result(b=2)
        result = elem.as_dict()
        assert result["result"] == {"b": 2}

    def test_as_dict_minimal(self) -> None:
        """Test as_dict with no optional fields."""
        elem = TraceElement(None, "action/0")
        result = elem.as_dict()
        assert "path" in result
        assert "timestamp" in result
        assert "child_id" not in result
        assert "error" not in result
        assert "result" not in result
        assert "changed_variables" not in result

    def test_as_dict_with_variables(self) -> None:
        """Test as_dict includes changed variables."""
        elem = TraceElement({"key": "val"}, "action/0")
        result = elem.as_dict()
        assert result["changed_variables"] == {"key": "val"}

    def test_reuse_by_child_default(self) -> None:
        """Test reuse_by_child defaults to False."""
        elem = TraceElement(None, "action/0")
        assert elem.reuse_by_child is False


class TestTraceStack:
    """Tests for trace stack operations."""

    def test_trace_stack_push_creates_list(self) -> None:
        """Test pushing to a None stack creates a new list."""
        trace_stack_cv.set(None)
        trace_stack_push(trace_stack_cv, "item1")
        assert trace_stack_cv.get() == ["item1"]

    def test_trace_stack_push_appends(self) -> None:
        """Test pushing appends to existing stack."""
        trace_stack_cv.set(["item1"])
        trace_stack_push(trace_stack_cv, "item2")
        assert trace_stack_cv.get() == ["item1", "item2"]

    def test_trace_stack_pop(self) -> None:
        """Test popping from stack."""
        trace_stack_cv.set(["item1", "item2"])
        trace_stack_pop(trace_stack_cv)
        assert trace_stack_cv.get() == ["item1"]

    def test_trace_stack_top_with_items(self) -> None:
        """Test getting top of stack."""
        trace_stack_cv.set(["item1", "item2"])
        assert trace_stack_top(trace_stack_cv) == "item2"

    def test_trace_stack_top_empty(self) -> None:
        """Test getting top of empty stack returns None."""
        trace_stack_cv.set([])
        assert trace_stack_top(trace_stack_cv) is None

    def test_trace_stack_top_none(self) -> None:
        """Test getting top of None stack returns None."""
        trace_stack_cv.set(None)
        assert trace_stack_top(trace_stack_cv) is None


class TestTracePath:
    """Tests for trace path operations."""

    def test_trace_path_push_string(self) -> None:
        """Test pushing a string suffix."""
        count = trace_path_push("action")
        assert count == 1
        assert trace_path_get() == "action"

    def test_trace_path_push_list(self) -> None:
        """Test pushing a list suffix."""
        count = trace_path_push(["action", "0"])
        assert count == 2
        assert trace_path_get() == "action/0"

    def test_trace_path_pop(self) -> None:
        """Test popping from trace path."""
        trace_path_push("action")
        trace_path_push("0")
        trace_path_pop(1)
        assert trace_path_get() == "action"

    def test_trace_path_get_empty(self) -> None:
        """Test getting empty trace path."""
        assert trace_path_get() == ""

    def test_trace_path_context_manager(self) -> None:
        """Test trace_path as context manager."""
        with trace_path("action"):
            assert trace_path_get() == "action"
            with trace_path("0"):
                assert trace_path_get() == "action/0"
            assert trace_path_get() == "action"
        assert trace_path_get() == ""

    def test_trace_path_context_manager_list(self) -> None:
        """Test trace_path context manager with list suffix."""
        with trace_path(["action", "0"]):
            assert trace_path_get() == "action/0"
        assert trace_path_get() == ""

    def test_trace_path_context_manager_exception(self) -> None:
        """Test trace_path pops even on exception."""
        with pytest.raises(ValueError), trace_path("action"):
            raise ValueError("test")
        assert trace_path_get() == ""


class TestTraceIdAndExecution:
    """Tests for trace ID and script execution."""

    def test_trace_id_set_and_get(self) -> None:
        """Test setting and getting trace id."""
        trace_id_set(("automation.test", "run_123"))
        assert trace_id_get() == ("automation.test", "run_123")

    def test_trace_id_get_default(self) -> None:
        """Test getting trace id when not set."""
        assert trace_id_get() is None

    def test_script_execution_set_and_get(self) -> None:
        """Test setting and getting script execution reason."""
        script_execution_cv.set(StopReason())
        script_execution_set("finished")
        assert script_execution_get() == "finished"

    def test_script_execution_set_with_response(self) -> None:
        """Test setting script execution with response."""
        stop = StopReason()
        script_execution_cv.set(stop)
        script_execution_set("finished", {"key": "value"})
        assert stop.response == {"key": "value"}

    def test_script_execution_get_none(self) -> None:
        """Test getting script execution when not set."""
        assert script_execution_get() is None

    def test_script_execution_set_when_none(self) -> None:
        """Test setting script execution when context var is None does nothing."""
        script_execution_cv.set(None)
        script_execution_set("finished")
        assert script_execution_get() is None


class TestTraceAppendAndGet:
    """Tests for trace_append_element and trace_get."""

    def test_trace_append_element(self) -> None:
        """Test appending a trace element."""
        elem = TraceElement(None, "action/0")
        trace_append_element(elem)
        trace_data = trace_cv.get()
        assert trace_data is not None
        assert "action/0" in trace_data
        assert len(trace_data["action/0"]) == 1

    def test_trace_append_element_multiple_same_path(self) -> None:
        """Test appending multiple elements to same path."""
        elem1 = TraceElement(None, "action/0")
        elem2 = TraceElement(None, "action/0")
        trace_append_element(elem1)
        trace_append_element(elem2)
        trace_data = trace_cv.get()
        assert len(trace_data["action/0"]) == 2

    def test_trace_append_element_with_maxlen(self) -> None:
        """Test appending with maxlen limits deque size."""
        for _i in range(5):
            trace_append_element(TraceElement(None, "action/0"), maxlen=3)
        trace_data = trace_cv.get()
        assert len(trace_data["action/0"]) == 3

    def test_trace_get_clears_by_default(self) -> None:
        """Test trace_get clears the trace by default."""
        trace_append_element(TraceElement(None, "action/0"))
        result = trace_get()
        assert result is not None
        # After clear, the cv is reset to empty dict
        assert trace_cv.get() == {}

    def test_trace_get_no_clear(self) -> None:
        """Test trace_get without clearing."""
        trace_append_element(TraceElement(None, "action/0"))
        result = trace_get(clear=False)
        assert result is not None
        assert trace_cv.get() is not None
        assert len(trace_cv.get()["action/0"]) == 1


class TestTraceClear:
    """Tests for trace_clear."""

    def test_trace_clear(self) -> None:
        """Test clearing trace resets all context vars."""
        trace_append_element(TraceElement(None, "action/0"))
        trace_stack_push(trace_stack_cv, "item")
        trace_path_push("path")
        variables_cv.set({"x": 1})

        trace_clear()

        assert trace_cv.get() == {}
        assert trace_stack_cv.get() is None
        assert trace_path_stack_cv.get() is None
        assert variables_cv.get() is None
        assert isinstance(script_execution_cv.get(), StopReason)


class TestTraceSetOnStack:
    """Tests for trace_set_child_id, trace_set_result, trace_update_result."""

    def test_trace_set_child_id(self) -> None:
        """Test setting child id on top of stack."""
        elem = TraceElement(None, "action/0")
        trace_stack_push(trace_stack_cv, elem)
        trace_set_child_id("script.test", "run_1")
        result = elem.as_dict()
        assert result["child_id"]["domain"] == "script"

    def test_trace_set_child_id_no_node(self) -> None:
        """Test setting child id when stack is empty does nothing."""
        trace_stack_cv.set([])
        trace_set_child_id("script.test", "run_1")

    def test_trace_set_result(self) -> None:
        """Test setting result on top of stack."""
        elem = TraceElement(None, "action/0")
        trace_stack_push(trace_stack_cv, elem)
        trace_set_result(choice="yes")
        result = elem.as_dict()
        assert result["result"] == {"choice": "yes"}

    def test_trace_update_result(self) -> None:
        """Test updating result on top of stack."""
        elem = TraceElement(None, "action/0")
        trace_stack_push(trace_stack_cv, elem)
        trace_set_result(a=1)
        trace_update_result(b=2)
        result = elem.as_dict()
        assert result["result"] == {"a": 1, "b": 2}


class TestStopReason:
    """Tests for StopReason."""

    def test_stop_reason_defaults(self) -> None:
        """Test StopReason default values."""
        stop = StopReason()
        assert stop.script_execution is None
        assert stop.response is None

    def test_stop_reason_set_values(self) -> None:
        """Test setting StopReason values."""
        stop = StopReason()
        stop.script_execution = "finished"
        stop.response = {"key": "value"}
        assert stop.script_execution == "finished"
        assert stop.response == {"key": "value"}


class TestAsyncTracePath:
    """Tests for async_trace_path decorator."""

    @pytest.mark.asyncio
    async def test_async_trace_path(self) -> None:
        """Test async_trace_path decorator."""

        @async_trace_path("action")
        async def my_coroutine() -> None:
            assert trace_path_get() == "action"

        await my_coroutine()
        assert trace_path_get() == ""

    @pytest.mark.asyncio
    async def test_async_trace_path_with_list(self) -> None:
        """Test async_trace_path decorator with list suffix."""

        @async_trace_path(["action", "0"])
        async def my_coroutine() -> None:
            assert trace_path_get() == "action/0"

        await my_coroutine()
        assert trace_path_get() == ""
