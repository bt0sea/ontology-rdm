from unittest.mock import Mock

import pytest

from app.services.write_coordinator import WriteCoordinator


def test_successful_graph_write_marks_ledger_succeeded() -> None:
    ledger = Mock()
    ledger.begin.return_value.status = "pending"
    coordinator = WriteCoordinator(ledger)
    graph_write = Mock(return_value={"ontologyId": "TASK-1", "name": "Task"})

    result = coordinator.execute(
        idempotency_key="key-1",
        operation="create_task",
        payload={"name": "Task", "ontologyId": "TASK-1"},
        graph_write=graph_write,
    )

    assert result["ontologyId"] == "TASK-1"
    ledger.succeed.assert_called_once_with("key-1", "TASK-1")


def test_failed_graph_write_marks_ledger_failed() -> None:
    ledger = Mock()
    ledger.begin.return_value.status = "pending"
    coordinator = WriteCoordinator(ledger)

    with pytest.raises(RuntimeError, match="graph failed"):
        coordinator.execute(
            idempotency_key="key-1",
            operation="create_task",
            payload={"ontologyId": "TASK-1"},
            graph_write=Mock(side_effect=RuntimeError("graph failed")),
        )

    error = ledger.fail.call_args.args[1]
    assert error["code"] == "RuntimeError"
    assert error["message"] == "graph failed"


def test_payload_hash_is_deterministic() -> None:
    assert WriteCoordinator.payload_hash({"b": 2, "a": 1}) == WriteCoordinator.payload_hash({"a": 1, "b": 2})
