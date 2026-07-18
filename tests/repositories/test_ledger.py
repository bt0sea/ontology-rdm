from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.repositories.ledger import Base, IdempotencyConflict, LedgerRepository


@pytest.fixture
def ledger() -> Iterator[LedgerRepository]:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, class_=Session, expire_on_commit=False)
    yield LedgerRepository(factory)
    engine.dispose()


def test_begin_returns_existing_success_for_duplicate_key(ledger: LedgerRepository) -> None:
    ledger.begin("key-1", "create_task", "hash")
    ledger.succeed("key-1", "TASK-1")

    result = ledger.begin("key-1", "create_task", "hash")

    assert result.status == "succeeded"
    assert result.result_id == "TASK-1"


def test_same_key_with_different_payload_conflicts(ledger: LedgerRepository) -> None:
    ledger.begin("key-1", "create_task", "hash-a")

    with pytest.raises(IdempotencyConflict):
        ledger.begin("key-1", "create_task", "hash-b")


def test_failure_preserves_structured_error(ledger: LedgerRepository) -> None:
    ledger.begin("key-1", "create_task", "hash")
    ledger.fail("key-1", {"code": "AXIOM", "message": "conflict"})

    result = ledger.get("key-1")

    assert result is not None
    assert result.status == "failed"
    assert result.error == {"code": "AXIOM", "message": "conflict"}
