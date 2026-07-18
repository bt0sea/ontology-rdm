from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from enum import Enum
from typing import Any, Protocol, TypeVar

from pydantic import BaseModel

from app.core.errors import OntologyDomainError

ResultT = TypeVar("ResultT")


class Ledger(Protocol):
    def begin(self, idempotency_key: str, operation: str, payload_hash: str) -> Any: ...

    def succeed(self, idempotency_key: str, result_id: str) -> Any: ...

    def fail(self, idempotency_key: str, error: dict[str, Any]) -> Any: ...


class WriteCoordinator:
    """Coordinates recoverable graph writes with the non-semantic SQL ledger."""

    def __init__(self, ledger: Ledger) -> None:
        self.ledger = ledger

    @staticmethod
    def payload_hash(payload: Mapping[str, Any] | BaseModel) -> str:
        raw = payload.model_dump(by_alias=True, mode="json") if isinstance(payload, BaseModel) else payload
        canonical = json.dumps(
            raw,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            default=WriteCoordinator._json_default,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def execute(
        self,
        *,
        idempotency_key: str,
        operation: str,
        payload: Mapping[str, Any] | BaseModel,
        graph_write: Callable[[], ResultT],
    ) -> ResultT | dict[str, Any]:
        entry = self.ledger.begin(idempotency_key, operation, self.payload_hash(payload))
        if entry.status == "succeeded":
            return {"ontologyId": entry.result_id, "idempotent": True}

        try:
            result = graph_write()
            result_id = self._result_id(result)
            self.ledger.succeed(idempotency_key, result_id)
            return result
        except Exception as error:
            payload_error = self._error_payload(error)
            self.ledger.fail(idempotency_key, payload_error)
            raise

    @staticmethod
    def _result_id(result: Any) -> str:
        if isinstance(result, BaseModel):
            value = result.model_dump(by_alias=True).get("ontologyId")
        elif isinstance(result, Mapping):
            value = result.get("ontologyId")
        else:
            value = result
        if value is None:
            raise ValueError("Graph write result must expose ontologyId")
        return str(value)

    @staticmethod
    def _error_payload(error: Exception) -> dict[str, Any]:
        if isinstance(error, OntologyDomainError):
            return error.as_dict()
        return {"code": type(error).__name__, "message": str(error)}

    @staticmethod
    def _json_default(value: Any) -> str:
        if isinstance(value, Enum):
            return str(value.value)
        return value.isoformat() if hasattr(value, "isoformat") else str(value)
