from pathlib import Path

import pytest

from app.ontology.registry import OntologyRegistry
from app.ontology.rules import RuleCatalog

EXPECTED_MAPPERS = {
    "weekly_overload",
    "parallel_primary_tasks",
    "overdue_task",
    "blocked_task",
    "missing_resource",
    "low_coverage",
    "high_defect_density",
    "milestone_risk",
    "missing_review",
    "high_efficiency",
}


def test_enabled_rules_have_exactly_one_mapper() -> None:
    catalog = RuleCatalog(OntologyRegistry.load(Path("ontology/domain.ttl")))

    assert catalog.enabled_mapping_keys == EXPECTED_MAPPERS
    catalog.assert_complete()


def test_query_uses_threshold_from_turtle() -> None:
    catalog = RuleCatalog(OntologyRegistry.load(Path("ontology/domain.ttl")))

    plan = catalog.build("RDM-R001", as_of="2026-07-17T00:00:00Z", scope_ids=[])

    assert plan.params["threshold"] == 40.0
    assert plan.params["window_days"] == 7
    assert "WorkLog" in plan.query
    assert "$threshold" in plan.query


def test_date_window_rule_converts_iso_datetime_before_comparing_dates() -> None:
    catalog = RuleCatalog(OntologyRegistry.load(Path("ontology/domain.ttl")))

    plan = catalog.build("RDM-R001", as_of="2026-07-17T00:00:00Z", scope_ids=[])

    assert "date(datetime($as_of))" in plan.query


@pytest.mark.parametrize(
    ("rule_id", "expected_fragments"),
    [
        (
            "RDM-R003",
            (
                "datetime(task.dueAt) < datetime($as_of)",
                "duration.between(datetime(task.dueAt), datetime($as_of))",
            ),
        ),
        (
            "RDM-R008",
            ("datetime(milestone.targetDate) <= datetime($as_of)",),
        ),
        (
            "RDM-R010",
            ("datetime(task.actualEndAt) <= datetime(task.plannedEndAt)",),
        ),
    ],
)
def test_temporal_rules_parse_serialized_datetime_properties(
    rule_id: str,
    expected_fragments: tuple[str, ...],
) -> None:
    catalog = RuleCatalog(OntologyRegistry.load(Path("ontology/domain.ttl")))

    plan = catalog.build(rule_id, as_of="2026-07-17T00:00:00Z", scope_ids=[])

    for fragment in expected_fragments:
        assert fragment in plan.query
