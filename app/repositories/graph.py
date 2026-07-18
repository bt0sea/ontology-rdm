from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from typing import Any, Protocol

from neo4j import Driver

from app.models.entities import OntologyEntity
from app.ontology.registry import OntologyRegistry


class GraphStorageUnavailable(RuntimeError):
    """Raised when a graph operation is requested without a live driver."""


class GraphDriver(Protocol):
    def execute_query(self, query: str, **kwargs: Any) -> Any: ...


def _quoted(identifier: str) -> str:
    return f"`{identifier}`"


class Neo4jGraphRepository:
    """Neo4j adapter whose dynamic identifiers must resolve in the ontology."""

    def __init__(self, registry: OntologyRegistry, driver: Driver | GraphDriver | None = None) -> None:
        self.registry = registry
        self.driver = driver

    def build_create(self, entity: OntologyEntity) -> tuple[str, dict[str, Any]]:
        term = self.registry.class_term(entity.ontology_class)
        labels = ["OntologyEntity"]
        if term.top_class is not None:
            labels.append(term.top_class)
        if term.name not in labels:
            labels.append(term.name)
        label_expression = ":".join(_quoted(label) for label in labels)
        properties = entity.model_dump(
            by_alias=True,
            mode="json",
            exclude={"ontology_class"},
            exclude_none=True,
        )
        return (
            f"CREATE (n:{label_expression}) SET n = $properties RETURN n",
            {"properties": properties},
        )

    def build_patch(self, ontology_id: str, properties: Mapping[str, Any]) -> tuple[str, dict[str, Any]]:
        for property_name in properties:
            self.registry.data_property(property_name)
        return (
            "MATCH (n:`OntologyEntity` {ontologyId: $ontology_id}) SET n += $properties RETURN n",
            {"ontology_id": ontology_id, "properties": dict(properties)},
        )

    def build_link(self, subject_id: str, relationship: str, object_id: str) -> tuple[str, dict[str, Any]]:
        relation = self.registry.object_property(relationship)
        query = (
            "MATCH (subject:`OntologyEntity` {ontologyId: $subject_id}) "
            "MATCH (object:`OntologyEntity` {ontologyId: $object_id}) "
            f"MERGE (subject)-[r:{_quoted(relation.name)}]->(object) "
            "RETURN subject, r, object"
        )
        return query, {"subject_id": subject_id, "object_id": object_id}

    def build_unlink(self, subject_id: str, relationship: str, object_id: str) -> tuple[str, dict[str, Any]]:
        relation = self.registry.object_property(relationship)
        query = (
            "MATCH (subject:`OntologyEntity` {ontologyId: $subject_id})"
            f"-[r:{_quoted(relation.name)}]->"
            "(object:`OntologyEntity` {ontologyId: $object_id}) "
            "DELETE r RETURN count(r) AS deleted"
        )
        return query, {"subject_id": subject_id, "object_id": object_id}

    def create(self, entity: OntologyEntity) -> dict[str, Any]:
        query, params = self.build_create(entity)
        rows = self._run(query, params)
        return self._node_data(rows[0]["n"])

    def get(self, ontology_id: str) -> dict[str, Any] | None:
        rows = self._run(
            "MATCH (n:`OntologyEntity` {ontologyId: $ontology_id}) RETURN n, labels(n) AS labels",
            {"ontology_id": ontology_id},
        )
        if not rows:
            return None
        result = self._node_data(rows[0]["n"])
        result["ontologyClass"] = self._concrete_class(rows[0]["labels"])
        return result

    def list_entities(
        self, ontology_class: str, *, offset: int = 0, limit: int = 50
    ) -> tuple[list[dict[str, Any]], int]:
        term = self.registry.class_term(ontology_class)
        label = _quoted(term.name)
        rows = self._run(
            f"MATCH (n:{label}) WITH n ORDER BY n.ontologyId "
            "WITH collect(n) AS allNodes "
            "RETURN allNodes[$offset..$offset + $limit] AS nodes, size(allNodes) AS total",
            {"offset": offset, "limit": limit},
        )
        if not rows:
            return [], 0
        return [self._node_data(node) for node in rows[0]["nodes"]], int(rows[0]["total"])

    def patch(self, ontology_id: str, properties: Mapping[str, Any]) -> dict[str, Any] | None:
        query, params = self.build_patch(ontology_id, properties)
        rows = self._run(query, params)
        return self._node_data(rows[0]["n"]) if rows else None

    def archive(self, ontology_id: str) -> dict[str, Any] | None:
        return self.patch(ontology_id, {"lifecycleStatus": "Archived"})

    def hard_delete_if_unlinked(self, ontology_id: str) -> bool:
        rows = self._run(
            "MATCH (n:`OntologyEntity` {ontologyId: $ontology_id}) "
            "OPTIONAL MATCH (n)-[r]-() WITH n, count(r) AS relationCount "
            "WHERE relationCount = 0 DELETE n RETURN count(n) AS deleted",
            {"ontology_id": ontology_id},
        )
        return bool(rows and rows[0]["deleted"])

    def link(self, subject_id: str, relationship: str, object_id: str) -> bool:
        query, params = self.build_link(subject_id, relationship, object_id)
        return bool(self._run(query, params))

    def unlink(self, subject_id: str, relationship: str, object_id: str) -> bool:
        query, params = self.build_unlink(subject_id, relationship, object_id)
        rows = self._run(query, params)
        return bool(rows and rows[0]["deleted"])

    def active_primary_tasks(self, personnel_id: str, excluding_task_id: str | None = None) -> list[str]:
        rows = self._run(
            "MATCH (task:`DevelopmentTask`)-[:`primaryAssignedTo`]->"
            "(person:`ResearchPersonnel` {ontologyId: $personnel_id}) "
            "WHERE task.taskStatus IN $active_statuses "
            "AND ($excluding_task_id IS NULL OR task.ontologyId <> $excluding_task_id) "
            "RETURN task.ontologyId AS ontologyId ORDER BY ontologyId",
            {
                "personnel_id": personnel_id,
                "excluding_task_id": excluding_task_id,
                "active_statuses": ["Planned", "InProgress", "Blocked", "InReview"],
            },
        )
        return [str(row["ontologyId"]) for row in rows]

    def logged_hours_for_day(self, personnel_id: str, work_date: date) -> float:
        rows = self._run(
            "MATCH (log:`WorkLog`)-[:`createdBy`]->"
            "(:`ResearchPersonnel` {ontologyId: $personnel_id}) "
            "WHERE log.workDate = $work_date "
            "RETURN coalesce(sum(log.loggedHours), 0.0) AS hours",
            {"personnel_id": personnel_id, "work_date": work_date.isoformat()},
        )
        return float(rows[0]["hours"]) if rows else 0.0

    def entity_labels(self, ontology_id: str) -> set[str]:
        rows = self._run(
            "MATCH (n:`OntologyEntity` {ontologyId: $ontology_id}) RETURN labels(n) AS labels",
            {"ontology_id": ontology_id},
        )
        return set(rows[0]["labels"]) if rows else set()

    def execute_rule(self, query: str, params: Mapping[str, Any]) -> list[dict[str, Any]]:
        return self._run(query, params)

    def personnel_workload(self, personnel_id: str, window_start: str, window_end: str) -> dict[str, Any]:
        rows = self._run(
            """
MATCH (person:`ResearchPersonnel` {ontologyId: $personnel_id})
CALL {
  WITH person
  OPTIONAL MATCH (task:`DevelopmentTask`)-[:`assignedTo`|`primaryAssignedTo`]->(person)
  WHERE task.taskStatus IN ['Planned', 'InProgress', 'Blocked', 'InReview']
  RETURN collect(DISTINCT task) AS tasks
}
CALL {
  WITH person
  OPTIONAL MATCH (log:`WorkLog`)-[:`createdBy`]->(person)
  WHERE date(log.workDate) >= date(datetime($window_start))
    AND date(log.workDate) <= date(datetime($window_end))
  RETURN coalesce(sum(log.loggedHours), 0.0) AS loggedHours
}
RETURN person.ontologyId AS personnelId, $window_start AS windowStart, $window_end AS windowEnd,
       loggedHours, size(tasks) AS activeTaskCount,
       size([task IN tasks WHERE (task)-[:`primaryAssignedTo`]->(person)]) AS activePrimaryTaskCount,
       loggedHours > coalesce(person.weeklyCapacityHours, 40.0) AS overloaded
""".strip(),
            {"personnel_id": personnel_id, "window_start": window_start, "window_end": window_end},
        )
        return (
            rows[0]
            if rows
            else {
                "personnelId": personnel_id,
                "windowStart": window_start,
                "windowEnd": window_end,
                "loggedHours": 0.0,
                "activeTaskCount": 0,
                "activePrimaryTaskCount": 0,
                "overloaded": False,
            }
        )

    def personnel_trace(self, personnel_id: str) -> dict[str, Any]:
        rows = self._run(
            """
MATCH (person:`ResearchPersonnel` {ontologyId: $personnel_id})
CALL {
  WITH person OPTIONAL MATCH (person)-[:`memberOfProject`]->(project:`Project`)
  RETURN collect(DISTINCT properties(project)) AS projects
}
CALL {
  WITH person OPTIONAL MATCH (task:`DevelopmentTask`)-[:`assignedTo`|`primaryAssignedTo`]->(person)
  RETURN collect(DISTINCT properties(task)) AS tasks
}
CALL {
  WITH person OPTIONAL MATCH (artifact:`DevelopmentArtifact`)-[:`createdBy`]->(person)
  WHERE NOT artifact:`WorkLog` AND NOT artifact:`ReviewRecord`
  RETURN collect(DISTINCT properties(artifact)) AS artifacts
}
CALL {
  WITH person OPTIONAL MATCH (person)-[:`reportsDefect`]->(defect:`Defect`)
  RETURN collect(DISTINCT properties(defect)) AS defects
}
CALL {
  WITH person OPTIONAL MATCH (review:`ReviewRecord`)-[:`createdBy`]->(person)
  RETURN collect(DISTINCT properties(review)) AS reviews
}
CALL {
  WITH person OPTIONAL MATCH (log:`WorkLog`)-[:`createdBy`]->(person)
  RETURN collect(DISTINCT properties(log)) AS workLogs
}
RETURN person.ontologyId AS personnelId, projects, tasks, artifacts, defects, reviews, workLogs
""".strip(),
            {"personnel_id": personnel_id},
        )
        return rows[0] if rows else {"personnelId": personnel_id}

    def personnel_efficiency(self, personnel_id: str) -> dict[str, Any]:
        rows = self._run(
            """
MATCH (person:`ResearchPersonnel` {ontologyId: $personnel_id})
CALL {
  WITH person
  OPTIONAL MATCH (commit:`CodeCommit`)-[:`createdBy`]->(person)
  RETURN coalesce(sum(commit.codeLines), 0) AS codeLines,
         coalesce(avg(commit.codeCoveragePercentage), 0.0) AS averageCoverage
}
CALL {
  WITH person
  OPTIONAL MATCH (task:`DevelopmentTask`)-[:`assignedTo`|`primaryAssignedTo`]->(person)
  WHERE task.taskStatus = 'Completed'
  RETURN collect(DISTINCT task) AS delivered
}
CALL {
  WITH person
  OPTIONAL MATCH (fix:`DefectFixTask`)-[:`assignedTo`|`primaryAssignedTo`]->(person)
  MATCH (fix)-[:`fixesDefect`]->(defect:`Defect`)
  WHERE defect.defectStatus IN ['Resolved', 'Closed']
  RETURN count(DISTINCT defect) AS fixedDefects
}
RETURN person.ontologyId AS personnelId, toInteger(codeLines) AS codeLines,
       fixedDefects, size(delivered) AS deliveredTasks, averageCoverage,
       CASE size(delivered) WHEN 0 THEN 0.0 ELSE
         100.0 * size([task IN delivered WHERE task.actualEndAt <= task.plannedEndAt]) / size(delivered)
       END AS onTimeRate
""".strip(),
            {"personnel_id": personnel_id},
        )
        return (
            rows[0]
            if rows
            else {
                "personnelId": personnel_id,
                "codeLines": 0,
                "fixedDefects": 0,
                "deliveredTasks": 0,
                "averageCoverage": 0.0,
                "onTimeRate": 0.0,
            }
        )

    def project_progress(self, project_id: str) -> dict[str, Any]:
        rows = self._run(
            """
MATCH (project:`Project` {ontologyId: $project_id})
OPTIONAL MATCH (task:`DevelopmentTask`)-[:`belongsToProject`]->(project)
WITH project, collect(DISTINCT task) AS tasks
RETURN project.ontologyId AS projectId, size(tasks) AS taskCount,
       size([task IN tasks WHERE task.taskStatus = 'Completed']) AS completedTaskCount,
       CASE size(tasks) WHEN 0 THEN 0.0 ELSE
         100.0 * size([task IN tasks WHERE task.taskStatus = 'Completed']) / size(tasks)
       END AS completionPercentage
""".strip(),
            {"project_id": project_id},
        )
        return (
            rows[0]
            if rows
            else {
                "projectId": project_id,
                "taskCount": 0,
                "completedTaskCount": 0,
                "completionPercentage": 0.0,
            }
        )

    def task_risks(self) -> list[dict[str, Any]]:
        rows = self._run(
            """
MATCH (risk:`TaskRiskAssessment`)-[:`assessesEntity`]->(task:`DevelopmentTask`)
WHERE risk.lifecycleStatus = 'Active'
RETURN risk {.*, subjectId: task.ontologyId} AS risk
ORDER BY risk.inferenceSeverity DESC, risk.createdAt DESC
""".strip(),
            {},
        )
        return [row["risk"] for row in rows]

    def inference_warnings(self) -> list[dict[str, Any]]:
        rows = self._run(
            """
MATCH (warning:`WorkloadWarning`)-[:`assessesEntity`]->(person:`ResearchPersonnel`)
WHERE warning.lifecycleStatus = 'Active'
RETURN warning {.*, subjectId: person.ontologyId} AS warning
ORDER BY warning.createdAt DESC
""".strip(),
            {},
        )
        return [row["warning"] for row in rows]

    def _run(self, query: str, params: Mapping[str, Any]) -> list[dict[str, Any]]:
        if self.driver is None:
            raise GraphStorageUnavailable("Neo4j driver is not configured")
        result = self.driver.execute_query(query, parameters_=dict(params))
        records = result.records if hasattr(result, "records") else result[0]
        return [record.data() if hasattr(record, "data") else dict(record) for record in records]

    @staticmethod
    def _node_data(node: Any) -> dict[str, Any]:
        if isinstance(node, dict):
            return dict(node)
        return dict(node.items())

    def _concrete_class(self, labels: list[str]) -> str:
        business_labels = [label for label in labels if label in self.registry.business_class_names]
        business_labels.sort(key=lambda label: self.registry.class_term(label).top_class == label)
        return business_labels[0]
