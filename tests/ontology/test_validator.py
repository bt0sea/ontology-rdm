from datetime import date
from pathlib import Path
from unittest.mock import Mock

import pytest

from app.core.errors import AxiomViolation
from app.ontology.registry import OntologyRegistry
from app.ontology.validator import OntologyValidator


@pytest.fixture
def graph() -> Mock:
    return Mock()


@pytest.fixture
def validator(graph: Mock) -> OntologyValidator:
    return OntologyValidator(OntologyRegistry.load(Path("ontology/domain.ttl")), graph)


def test_second_active_primary_task_is_rejected(validator: OntologyValidator, graph: Mock) -> None:
    graph.active_primary_tasks.return_value = ["TASK-EXISTING"]

    with pytest.raises(AxiomViolation) as error:
        validator.validate_primary_assignment("PERSON-1", "TASK-NEW")

    assert error.value.axiom_or_rule_id == "AXIOM-SINGLE-ACTIVE-PRIMARY"


def test_daily_hours_above_24_are_rejected(validator: OntologyValidator, graph: Mock) -> None:
    graph.logged_hours_for_day.return_value = 20

    with pytest.raises(AxiomViolation) as error:
        validator.validate_work_log("PERSON-1", date(2026, 7, 17), 5)

    assert error.value.axiom_or_rule_id == "AXIOM-DAILY-HOURS-LIMIT"


def test_irreflexive_task_relationship_is_rejected(validator: OntologyValidator) -> None:
    with pytest.raises(AxiomViolation) as error:
        validator.validate_relationship("TASK-1", "dependsOn", "TASK-1")

    assert error.value.axiom_or_rule_id == "AXIOM-IRREFLEXIVE-RELATION"


def test_relationship_domain_and_range_are_enforced(validator: OntologyValidator, graph: Mock) -> None:
    graph.entity_labels.side_effect = [
        {"OntologyEntity", "ResearchPersonnel", "Developer"},
        {"OntologyEntity", "Project", "ProductProject"},
    ]

    with pytest.raises(AxiomViolation) as error:
        validator.validate_relationship("P-1", "primaryAssignedTo", "PROJECT-1")

    assert error.value.axiom_or_rule_id == "AXIOM-RELATION-DOMAIN-RANGE"


def test_pending_subject_relationship_uses_declared_class(validator: OntologyValidator, graph: Mock) -> None:
    graph.entity_labels.return_value = {
        "OntologyEntity",
        "ResearchPersonnel",
        "Developer",
    }

    validator.validate_new_subject_relationship("CodeCommit", "COMMIT-1", "createdBy", "P-1")

    graph.entity_labels.assert_called_once_with("P-1")
