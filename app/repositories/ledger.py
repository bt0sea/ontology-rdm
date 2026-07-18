from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, DateTime, String, UniqueConstraint, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


class IdempotencyConflict(RuntimeError):
    """The idempotency key was reused for a different operation or payload."""


class LedgerRecordNotFound(RuntimeError):
    """A ledger transition named a record that does not exist."""


class Base(DeclarativeBase):
    pass


def utc_now() -> datetime:
    return datetime.now(UTC)


class OperationLedger(Base):
    __tablename__ = "operation_ledger"

    idempotency_key: Mapped[str] = mapped_column(String(128), primary_key=True)
    operation: Mapped[str] = mapped_column(String(128), nullable=False)
    payload_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="pending")
    result_id: Mapped[str | None] = mapped_column(String(255))
    error_json: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


class IntegrationEvent(Base):
    __tablename__ = "integration_event"
    __table_args__ = (UniqueConstraint("source", "event_id", name="uq_integration_source_event"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(32), nullable=False)
    event_id: Mapped[str] = mapped_column(String(255), nullable=False)
    payload_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="pending")
    result_id: Mapped[str | None] = mapped_column(String(255))
    error_json: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


@dataclass(frozen=True, slots=True)
class LedgerEntry:
    idempotency_key: str
    operation: str
    payload_hash: str
    status: str
    result_id: str | None
    error: dict[str, Any] | None


class LedgerRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def begin(self, idempotency_key: str, operation: str, payload_hash: str) -> LedgerEntry:
        with self.session_factory.begin() as session:
            record = session.get(OperationLedger, idempotency_key)
            if record is not None:
                if record.operation != operation or record.payload_hash != payload_hash:
                    raise IdempotencyConflict(f"Idempotency key {idempotency_key} belongs to a different payload")
                return self._entry(record)
            record = OperationLedger(
                idempotency_key=idempotency_key,
                operation=operation,
                payload_hash=payload_hash,
                status="pending",
            )
            session.add(record)
            session.flush()
            return self._entry(record)

    def succeed(self, idempotency_key: str, result_id: str) -> LedgerEntry:
        return self._transition(idempotency_key, "succeeded", result_id=result_id)

    def fail(self, idempotency_key: str, error: dict[str, Any]) -> LedgerEntry:
        return self._transition(idempotency_key, "failed", error=error)

    def get(self, idempotency_key: str) -> LedgerEntry | None:
        with self.session_factory() as session:
            record = session.get(OperationLedger, idempotency_key)
            return self._entry(record) if record is not None else None

    def begin_integration_event(self, source: str, event_id: str, payload_hash: str) -> IntegrationEvent:
        with self.session_factory.begin() as session:
            record = session.scalar(
                select(IntegrationEvent).where(
                    IntegrationEvent.source == source,
                    IntegrationEvent.event_id == event_id,
                )
            )
            if record is not None:
                if record.payload_hash != payload_hash:
                    raise IdempotencyConflict(f"Integration event {source}/{event_id} changed payload")
                session.expunge(record)
                return record
            record = IntegrationEvent(source=source, event_id=event_id, payload_hash=payload_hash)
            session.add(record)
            session.flush()
            session.expunge(record)
            return record

    def complete_integration_event(self, source: str, event_id: str, result_id: str) -> None:
        self._transition_integration(source, event_id, "succeeded", result_id=result_id)

    def fail_integration_event(self, source: str, event_id: str, error: dict[str, Any]) -> None:
        self._transition_integration(source, event_id, "failed", error=error)

    def _transition_integration(
        self,
        source: str,
        event_id: str,
        status: str,
        *,
        result_id: str | None = None,
        error: dict[str, Any] | None = None,
    ) -> None:
        with self.session_factory.begin() as session:
            record = session.scalar(
                select(IntegrationEvent).where(
                    IntegrationEvent.source == source,
                    IntegrationEvent.event_id == event_id,
                )
            )
            if record is None:
                raise LedgerRecordNotFound(f"{source}/{event_id}")
            record.status = status
            record.result_id = result_id
            record.error_json = error
            record.updated_at = utc_now()

    def _transition(
        self,
        idempotency_key: str,
        status: str,
        *,
        result_id: str | None = None,
        error: dict[str, Any] | None = None,
    ) -> LedgerEntry:
        with self.session_factory.begin() as session:
            record = session.get(OperationLedger, idempotency_key)
            if record is None:
                raise LedgerRecordNotFound(idempotency_key)
            record.status = status
            record.result_id = result_id
            record.error_json = error
            record.updated_at = utc_now()
            session.flush()
            return self._entry(record)

    @staticmethod
    def _entry(record: OperationLedger) -> LedgerEntry:
        return LedgerEntry(
            idempotency_key=record.idempotency_key,
            operation=record.operation,
            payload_hash=record.payload_hash,
            status=record.status,
            result_id=record.result_id,
            error=record.error_json,
        )
