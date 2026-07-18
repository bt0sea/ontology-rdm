from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any

from app.models.base import InferenceSeverity
from app.models.commands import InferenceRequest
from app.models.entities import (
    DevelopmentArtifact,
    EfficiencyMetric,
    QualityAssessment,
    TaskRiskAssessment,
    WorkloadWarning,
)
from app.models.results import InferenceResult
from app.ontology.rules import RuleCatalog
from app.repositories.graph import Neo4jGraphRepository

RESULT_CLASS_BY_RULE = {
    "RDM-R001": "WorkloadWarning",
    "RDM-R002": "WorkloadWarning",
    "RDM-R003": "TaskRiskAssessment",
    "RDM-R004": "TaskRiskAssessment",
    "RDM-R005": "TaskRiskAssessment",
    "RDM-R006": "QualityAssessment",
    "RDM-R007": "QualityAssessment",
    "RDM-R008": "TaskRiskAssessment",
    "RDM-R009": "QualityAssessment",
    "RDM-R010": "EfficiencyMetric",
}


class InferenceService:
    def __init__(self, *, graph: Neo4jGraphRepository, catalog: RuleCatalog) -> None:
        self.graph = graph
        self.catalog = catalog
        self.catalog.assert_complete()

    def run(self, request: InferenceRequest) -> list[InferenceResult]:
        as_of = request.as_of or datetime.now(UTC).isoformat()
        results: list[InferenceResult] = []
        for rule in self.catalog.selected_rules(request.rule_ids):
            plan = self.catalog.build(rule.rule_id, as_of=as_of, scope_ids=request.scope_ids)
            for hit in self.graph.execute_rule(plan.query, plan.params):
                result = self._normalize(rule.rule_id, hit, as_of)
                if request.persist:
                    result.persisted_id = self._persist(result)
                results.append(result)
        return results

    def _normalize(self, rule_id: str, hit: dict[str, Any], as_of: str) -> InferenceResult:
        rule = self.catalog.registry.rule(rule_id)
        return InferenceResult(
            rule_id=rule_id,
            mapping_key=rule.mapping_key,
            subject_id=str(hit["subjectId"]),
            result_class=RESULT_CLASS_BY_RULE[rule_id],
            severity=InferenceSeverity(rule.severity),
            evidence_ids=[str(value) for value in hit.get("evidenceIds", [])],
            evaluation_window=f"{as_of}/P{rule.window_days}D",
            value=float(hit["value"]) if hit.get("value") is not None else None,
        )

    def _persist(self, result: InferenceResult) -> str:
        identity = f"{result.rule_id}|{result.subject_id}|{result.evaluation_window}"
        ontology_id = "INF-" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
        common = {
            "ontology_id": ontology_id,
            "name": f"{result.rule_id}:{result.subject_id}",
            "derived_rule_id": result.rule_id,
            "inference_severity": result.severity,
            "evaluation_window": result.evaluation_window,
            "evidence_ids": result.evidence_ids,
        }
        entity: DevelopmentArtifact
        if result.result_class == "WorkloadWarning":
            entity = WorkloadWarning(**common)
        elif result.result_class == "TaskRiskAssessment":
            entity = TaskRiskAssessment(**common)
        elif result.result_class == "QualityAssessment":
            entity = QualityAssessment(**common)
        else:
            entity = EfficiencyMetric(
                **common,
                metric_name=result.mapping_key,
                metric_value=result.value or 0.0,
            )

        if self.graph.get(ontology_id) is None:
            self.graph.create(entity)
        else:
            self.graph.patch(
                ontology_id,
                entity.model_dump(
                    by_alias=True,
                    mode="json",
                    exclude={"ontology_class"},
                    exclude_none=True,
                ),
            )
        self.graph.link(ontology_id, "assessesEntity", result.subject_id)
        for evidence_id in result.evidence_ids:
            if "DevelopmentArtifact" in self.graph.entity_labels(evidence_id):
                self.graph.link(ontology_id, "evidencedByArtifact", evidence_id)
        return ontology_id
