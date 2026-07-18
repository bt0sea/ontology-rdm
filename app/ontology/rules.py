from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from app.ontology.registry import OntologyRegistry, RuleTerm, UnknownOntologyTerm


@dataclass(frozen=True, slots=True)
class RulePlan:
    rule: RuleTerm
    query: str
    params: dict[str, object]


RuleBuilder = Callable[[RuleTerm], str]


def _scope(variable: str) -> str:
    return f"(size($scope_ids) = 0 OR {variable}.ontologyId IN $scope_ids)"


def _weekly_overload(_rule: RuleTerm) -> str:
    return f"""
MATCH (person:`ResearchPersonnel`)
WHERE {_scope("person")}
OPTIONAL MATCH (log:`WorkLog`)-[:`createdBy`]->(person)
WHERE date(log.workDate) >= date(datetime($as_of)) - duration({{days: $window_days}})
  AND date(log.workDate) <= date(datetime($as_of))
WITH person, coalesce(sum(log.loggedHours), 0.0) AS metric,
     [item IN collect(log.ontologyId) WHERE item IS NOT NULL] AS evidenceIds
WHERE metric > $threshold
RETURN person.ontologyId AS subjectId, evidenceIds, metric AS value
""".strip()


def _parallel_primary_tasks(_rule: RuleTerm) -> str:
    return f"""
MATCH (task:`DevelopmentTask`)-[:`primaryAssignedTo`]->(person:`ResearchPersonnel`)
WHERE task.taskStatus IN ['Planned', 'InProgress', 'Blocked', 'InReview']
  AND {_scope("person")}
WITH person, count(DISTINCT task) AS metric, collect(DISTINCT task.ontologyId) AS evidenceIds
WHERE metric > $threshold
RETURN person.ontologyId AS subjectId, evidenceIds, toFloat(metric) AS value
""".strip()


def _overdue_task(_rule: RuleTerm) -> str:
    return f"""
MATCH (task:`DevelopmentTask`)
WHERE {_scope("task")}
  AND datetime(task.dueAt) < datetime($as_of)
  AND coalesce(task.completionPercentage, 0.0) < 100.0
  AND NOT task.taskStatus IN ['Completed', 'Cancelled']
RETURN task.ontologyId AS subjectId, [task.ontologyId] AS evidenceIds,
       duration.between(datetime(task.dueAt), datetime($as_of)).days AS value
""".strip()


def _blocked_task(_rule: RuleTerm) -> str:
    return f"""
MATCH (task:`DevelopmentTask`)-[:`blockedBy`]->(blocker:`DevelopmentTask`)
WHERE {_scope("task")}
  AND NOT blocker.taskStatus IN ['Completed', 'Cancelled']
WITH task, count(DISTINCT blocker) AS metric, collect(DISTINCT blocker.ontologyId) AS evidenceIds
WHERE metric > $threshold
RETURN task.ontologyId AS subjectId, evidenceIds, toFloat(metric) AS value
""".strip()


def _missing_resource(_rule: RuleTerm) -> str:
    return f"""
MATCH (task:`DevelopmentTask`)-[:`requiresResource`]->(resource:`DevelopmentResource`)
WHERE {_scope("task")}
  AND task.taskStatus IN ['Planned', 'InProgress', 'Blocked', 'InReview']
WITH task, collect(resource) AS resources
WITH task, [resource IN resources WHERE resource.resourceStatus <> 'Available'] AS unavailable
WHERE size(unavailable) > $threshold
RETURN task.ontologyId AS subjectId,
       [resource IN unavailable | resource.ontologyId] AS evidenceIds,
       toFloat(size(unavailable)) AS value
""".strip()


def _low_coverage(_rule: RuleTerm) -> str:
    return f"""
MATCH (artifact:`CodeCommit`)
WHERE {_scope("artifact")}
  AND artifact.codeCoveragePercentage < $threshold
RETURN artifact.ontologyId AS subjectId, [artifact.ontologyId] AS evidenceIds,
       artifact.codeCoveragePercentage AS value
""".strip()


def _high_defect_density(_rule: RuleTerm) -> str:
    return f"""
MATCH (artifact:`DevelopmentArtifact`)-[:`artifactForTask`]->(task:`DevelopmentTask`)
MATCH (task)-[:`hasDefect`]->(defect:`Defect`)
WHERE {_scope("artifact")} AND coalesce(artifact.codeLines, 0) > 0
WITH artifact, count(DISTINCT defect) * 1000.0 / artifact.codeLines AS metric,
     collect(DISTINCT defect.ontologyId) AS evidenceIds
WHERE metric > $threshold
RETURN artifact.ontologyId AS subjectId, evidenceIds, metric AS value
""".strip()


def _milestone_risk(_rule: RuleTerm) -> str:
    return f"""
MATCH (milestone:`Milestone`)<-[:`targetsMilestone`]-(task:`DevelopmentTask`)
WHERE {_scope("milestone")}
  AND datetime(milestone.targetDate) <= datetime($as_of) + duration({{days: $window_days}})
WITH milestone, collect(DISTINCT task) AS tasks
WITH milestone, tasks,
     100.0 * size([task IN tasks WHERE task.taskStatus <> 'Completed']) / size(tasks) AS metric
WHERE metric > $threshold
RETURN milestone.ontologyId AS subjectId,
       [task IN tasks WHERE task.taskStatus <> 'Completed' | task.ontologyId] AS evidenceIds,
       metric AS value
""".strip()


def _missing_review(_rule: RuleTerm) -> str:
    return f"""
MATCH (artifact:`CodeCommit`)
WHERE {_scope("artifact")}
  AND NOT (artifact)-[:`reviewedBy`]->(:`ResearchPersonnel`)
RETURN artifact.ontologyId AS subjectId, [artifact.ontologyId] AS evidenceIds, 0.0 AS value
""".strip()


def _high_efficiency(_rule: RuleTerm) -> str:
    return f"""
MATCH (task:`DevelopmentTask`)-[:`assignedTo`|`primaryAssignedTo`]->(person:`ResearchPersonnel`)
WHERE {_scope("person")} AND task.taskStatus = 'Completed'
WITH person, collect(DISTINCT task) AS tasks
OPTIONAL MATCH (artifact:`CodeCommit`)-[:`createdBy`]->(person)
WITH person, tasks, avg(artifact.codeCoveragePercentage) AS coverage,
     100.0 * size([
       task IN tasks WHERE datetime(task.actualEndAt) <= datetime(task.plannedEndAt)
     ]) / size(tasks) AS onTime,
     100.0 * reduce(actual = 0.0, task IN tasks | actual + coalesce(task.actualHours, 0.0)) /
       CASE reduce(planned = 0.0, task IN tasks | planned + coalesce(task.plannedHours, 0.0))
         WHEN 0 THEN 1
         ELSE reduce(planned = 0.0, task IN tasks | planned + coalesce(task.plannedHours, 0.0))
       END AS utilization
OPTIONAL MATCH (defect:`Defect`)-[:`affectsTask`]->(assigned:`DevelopmentTask`)
  -[:`assignedTo`|`primaryAssignedTo`]->(person)
WHERE defect.defectSeverity = 'Critical'
WITH person, tasks, coverage, onTime, utilization, count(DISTINCT defect) AS criticalDefects
WHERE onTime >= $threshold AND utilization <= $secondary_threshold
  AND coverage >= $tertiary_threshold AND criticalDefects = 0
RETURN person.ontologyId AS subjectId,
       [task IN tasks | task.ontologyId] AS evidenceIds, onTime AS value
""".strip()


DEFAULT_MAPPERS: Mapping[str, RuleBuilder] = MappingProxyType(
    {
        "weekly_overload": _weekly_overload,
        "parallel_primary_tasks": _parallel_primary_tasks,
        "overdue_task": _overdue_task,
        "blocked_task": _blocked_task,
        "missing_resource": _missing_resource,
        "low_coverage": _low_coverage,
        "high_defect_density": _high_defect_density,
        "milestone_risk": _milestone_risk,
        "missing_review": _missing_review,
        "high_efficiency": _high_efficiency,
    }
)


class RuleCatalog:
    def __init__(
        self,
        registry: OntologyRegistry,
        mappers: Mapping[str, RuleBuilder] = DEFAULT_MAPPERS,
    ) -> None:
        self.registry = registry
        self.mappers = MappingProxyType(dict(mappers))

    @property
    def enabled_mapping_keys(self) -> set[str]:
        return {rule.mapping_key for rule in self.registry.rules.values() if rule.enabled}

    def assert_complete(self) -> None:
        ontology_keys = {rule.mapping_key for rule in self.registry.rules.values()}
        mapper_keys = set(self.mappers)
        if ontology_keys != mapper_keys:
            missing = sorted(ontology_keys - mapper_keys)
            extra = sorted(mapper_keys - ontology_keys)
            raise ValueError(f"Rule mapper mismatch; missing={missing}, extra={extra}")

    def selected_rules(self, rule_ids: list[str]) -> list[RuleTerm]:
        if not rule_ids:
            return [rule for rule in self.registry.rules.values() if rule.enabled]
        selected = []
        for rule_id in rule_ids:
            rule = self.registry.rule(rule_id)
            if rule.enabled:
                selected.append(rule)
        return selected

    def build(self, rule_id: str, *, as_of: str, scope_ids: list[str]) -> RulePlan:
        rule = self.registry.rule(rule_id)
        try:
            builder = self.mappers[rule.mapping_key]
        except KeyError as error:
            raise UnknownOntologyTerm("rule mapper", rule.mapping_key) from error
        return RulePlan(
            rule=rule,
            query=builder(rule),
            params={
                "as_of": as_of,
                "scope_ids": scope_ids,
                "threshold": rule.threshold,
                "secondary_threshold": rule.secondary_threshold,
                "tertiary_threshold": rule.tertiary_threshold,
                "window_days": rule.window_days,
            },
        )
