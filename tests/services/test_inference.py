from pathlib import Path
from unittest.mock import Mock

import pytest

from app.models.commands import InferenceRequest
from app.ontology.registry import OntologyRegistry
from app.ontology.rules import RuleCatalog
from app.services.inference import InferenceService


@pytest.mark.parametrize(
    ("rule_id", "result_class"),
    [
        ("RDM-R001", "WorkloadWarning"),
        ("RDM-R002", "WorkloadWarning"),
        ("RDM-R003", "TaskRiskAssessment"),
        ("RDM-R004", "TaskRiskAssessment"),
        ("RDM-R005", "TaskRiskAssessment"),
        ("RDM-R006", "QualityAssessment"),
        ("RDM-R007", "QualityAssessment"),
        ("RDM-R008", "TaskRiskAssessment"),
        ("RDM-R009", "QualityAssessment"),
        ("RDM-R010", "EfficiencyMetric"),
    ],
)
def test_all_rules_normalize_to_declared_result_class(rule_id: str, result_class: str) -> None:
    graph = Mock()
    graph.execute_rule.return_value = [{"subjectId": "SUBJECT-1", "evidenceIds": [], "value": 1.0}]
    service = InferenceService(
        graph=graph,
        catalog=RuleCatalog(OntologyRegistry.load(Path("ontology/domain.ttl"))),
    )

    [result] = service.run(
        InferenceRequest(
            ruleIds=[rule_id],
            asOf="2026-07-17T00:00:00Z",
        )
    )

    assert result.result_class == result_class


def test_inference_normalizes_rule_hit_without_persisting() -> None:
    graph = Mock()
    graph.execute_rule.return_value = [{"subjectId": "P-1", "evidenceIds": ["WL-1"], "value": 45.0}]
    service = InferenceService(
        graph=graph,
        catalog=RuleCatalog(OntologyRegistry.load(Path("ontology/domain.ttl"))),
    )

    results = service.run(
        InferenceRequest(
            ruleIds=["RDM-R001"],
            asOf="2026-07-17T00:00:00Z",
            persist=False,
        )
    )

    assert len(results) == 1
    assert results[0].rule_id == "RDM-R001"
    assert results[0].result_class == "WorkloadWarning"
    assert results[0].subject_id == "P-1"
    graph.create.assert_not_called()


def test_persisted_inference_creates_assessment_relationship() -> None:
    graph = Mock()
    graph.execute_rule.return_value = [{"subjectId": "P-1", "evidenceIds": ["WL-1"], "value": 45.0}]
    graph.get.return_value = None
    graph.entity_labels.return_value = {"OntologyEntity", "DevelopmentArtifact", "WorkLog"}
    service = InferenceService(
        graph=graph,
        catalog=RuleCatalog(OntologyRegistry.load(Path("ontology/domain.ttl"))),
    )

    results = service.run(
        InferenceRequest(
            ruleIds=["RDM-R001"],
            asOf="2026-07-17T00:00:00Z",
            persist=True,
        )
    )

    assessment_id = graph.create.call_args.args[0].ontology_id
    graph.link.assert_any_call(assessment_id, "assessesEntity", "P-1")
    graph.link.assert_any_call(assessment_id, "evidencedByArtifact", "WL-1")
    assert results[0].persisted_id == assessment_id


def test_existing_inference_patches_only_data_properties() -> None:
    graph = Mock()
    graph.execute_rule.return_value = [{"subjectId": "P-1", "evidenceIds": [], "value": 45.0}]
    graph.get.return_value = {"ontologyId": "existing"}
    service = InferenceService(
        graph=graph,
        catalog=RuleCatalog(OntologyRegistry.load(Path("ontology/domain.ttl"))),
    )

    service.run(
        InferenceRequest(
            ruleIds=["RDM-R001"],
            asOf="2026-07-17T00:00:00Z",
            persist=True,
        )
    )

    patched_properties = graph.patch.call_args.args[1]
    assert "ontologyClass" not in patched_properties
