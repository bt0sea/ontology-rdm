# Ontology-Driven R&D Management Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a directly runnable FastAPI reference system whose models, validation, Neo4j persistence, inference, analytics, and Git/Jira mappings are governed by one OWL/Turtle R&D management ontology.

**Architecture:** `ontology/domain.ttl` is the semantic source of truth. A startup registry resolves every class, data property, object property, restriction, and SWRL mapping before explicit Pydantic models, graph repositories, validators, and services are used. Neo4j stores semantic facts and serves all analytics; MySQL stores only idempotency and audit ledger records.

**Tech Stack:** Python 3.12, FastAPI, Pydantic 2, RDFLib, Neo4j 5, SQLAlchemy 2, Alembic, MySQL 8, PyMySQL, pytest, HTTPX, Docker Compose.

---

## File Map

Create these focused units:

- `ontology/domain.ttl`: all OWL classes, properties, restrictions, annotations, and ten SWRL rules.
- `app/core/config.py`: environment-backed application settings.
- `app/core/errors.py`: typed domain errors and FastAPI exception handlers.
- `app/ontology/terms.py`: stable ontology namespace and local-name constants.
- `app/ontology/registry.py`: RDFLib loader and read-only ontology registry.
- `app/ontology/validator.py`: local and graph-backed axiom validation.
- `app/ontology/rules.py`: SWRL metadata loader, mapper registry, and ten controlled rule queries.
- `app/models/base.py`: common ontology entity fields and enums.
- `app/models/entities.py`: seven top-level models and every concrete subclass.
- `app/models/commands.py`: relationship, work-log, upload, pagination, and patch commands.
- `app/models/results.py`: inference, trace, workload, progress, and error responses.
- `app/repositories/graph.py`: allowlisted Neo4j CRUD, relationship, trace, aggregate, and inference primitives.
- `app/repositories/ledger.py`: SQLAlchemy ledger tables and idempotent request operations.
- `app/services/write_coordinator.py`: ledger-plus-graph recoverable write flow.
- `app/services/resources.py`: resource CRUD and relationship orchestration.
- `app/services/inference.py`: rule execution and optional materialization.
- `app/services/analytics.py`: ontology-path analytics and trace orchestration.
- `app/integrations/git.py`: Git event to ontology command mapping.
- `app/integrations/jira.py`: Jira event to ontology command mapping.
- `app/api/*.py`: thin route modules grouped by responsibility.
- `scripts/init_neo4j.py`: ontology metadata and schema initialization.
- `alembic/`: MySQL ledger migration.
- `tests/`: unit, API, integration, fixtures, and acceptance coverage.

Because the current directory is not a Git repository, every commit checkpoint below requires `git init` once before execution. Do not initialize Git until the user selects an execution approach.

### Task 1: Bootstrap the Python Application

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `app/__init__.py`
- Create: `app/core/config.py`
- Create: `app/main.py`
- Create: `tests/conftest.py`
- Create: `tests/api/test_health.py`

- [ ] **Step 1: Write the failing health test**

```python
from fastapi.testclient import TestClient

from app.main import create_app


def test_health_returns_service_status() -> None:
    response = TestClient(create_app(run_lifespan=False)).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "ontology-rdm"}
```

- [ ] **Step 2: Run the test and confirm the app is missing**

Run: `pytest tests/api/test_health.py -q`

Expected: FAIL while importing `app.main`.

- [ ] **Step 3: Add dependencies, settings, app factory, and health route**

Use a `src`-free package layout. Define `Settings(BaseSettings)` with `ontology_path`, `neo4j_uri`, `neo4j_user`, `neo4j_password`, `mysql_dsn`, `upload_dir`, and `max_upload_bytes`. Implement `create_app(run_lifespan: bool = True) -> FastAPI`; the disabled lifespan path is used only by isolated API tests.

- [ ] **Step 4: Run bootstrap verification**

Run: `pytest tests/api/test_health.py -q`

Expected: `1 passed`.

- [ ] **Step 5: Commit the bootstrap**

```bash
git add pyproject.toml .env.example app tests/api/test_health.py tests/conftest.py
git commit -m "chore: bootstrap ontology management API"
```

### Task 2: Define and Test the Complete OWL Ontology

**Files:**
- Create: `ontology/domain.ttl`
- Create: `tests/ontology/test_domain_ontology.py`

- [ ] **Step 1: Write ontology contract tests**

The test must parse Turtle with RDFLib and assert:

```python
TOP_CLASSES = {
    "ResearchPersonnel", "Project", "DevelopmentTask", "Defect",
    "DevelopmentArtifact", "DevelopmentResource", "Milestone",
}
RULE_IDS = {f"RDM-R{i:03d}" for i in range(1, 11)}

assert TOP_CLASSES <= owl_class_local_names(graph)
assert RULE_IDS == swrl_rule_ids(graph)
assert all_properties_have_domain_and_range(graph)
assert top_classes_are_all_disjoint(graph, TOP_CLASSES)
assert data_range(graph, "completionPercentage") == (0, 100)
assert data_range(graph, "codeCoveragePercentage") == (0, 100)
assert data_range(graph, "loggedHours") == (0, 24)
```

Also assert every rule has `mappingKey`, `enabled`, `severity`, and threshold/window annotations required by its mapper.

- [ ] **Step 2: Run the ontology tests and confirm the file is missing**

Run: `pytest tests/ontology/test_domain_ontology.py -q`

Expected: FAIL with `FileNotFoundError: ontology/domain.ttl`.

- [ ] **Step 3: Implement `domain.ttl`**

Declare the seven top-level classes and every subclass from design section 4.2. Declare all inverse object-property pairs from section 4.3 with explicit domain/range. Declare common and class-specific data properties from section 4.4, `owl:hasKey` on `ontologyId`, functional status properties, enumerated status/priority/severity datatypes, numeric facet restrictions, cardinality-one `primaryAssignedTo`, and the all-disjoint axiom.

Define `RDM-R001` through `RDM-R010` as `swrl:Imp` individuals. Each body/head must reference only declared ontology terms. Add `rdm:mappingKey`, `rdm:ruleId`, `rdm:enabled`, `rdm:severity`, and typed threshold/window annotations; use mapping keys `weekly_overload`, `parallel_primary_tasks`, `overdue_task`, `blocked_task`, `missing_resource`, `low_coverage`, `high_defect_density`, `milestone_risk`, `missing_review`, and `high_efficiency`.

- [ ] **Step 4: Run the ontology contract**

Run: `pytest tests/ontology/test_domain_ontology.py -q`

Expected: all ontology tests PASS.

- [ ] **Step 5: Commit the ontology**

```bash
git add ontology/domain.ttl tests/ontology/test_domain_ontology.py
git commit -m "feat: define research management OWL ontology"
```

### Task 3: Build the Ontology Registry

**Files:**
- Create: `app/ontology/__init__.py`
- Create: `app/ontology/terms.py`
- Create: `app/ontology/registry.py`
- Create: `tests/ontology/test_registry.py`

- [ ] **Step 1: Write failing registry tests**

```python
def test_registry_resolves_declared_terms(registry: OntologyRegistry) -> None:
    assert registry.class_term("CodingTask").top_class == "DevelopmentTask"
    assert registry.data_property("plannedHours").python_type is float
    relation = registry.object_property("primaryAssignedTo")
    assert relation.domain == "DevelopmentTask"
    assert relation.range == "ResearchPersonnel"
    assert relation.inverse == "primaryResponsibleFor"


def test_registry_rejects_unknown_terms(registry: OntologyRegistry) -> None:
    with pytest.raises(UnknownOntologyTerm):
        registry.object_property("OWNS_RANDOM_THING")
```

- [ ] **Step 2: Run tests to verify missing implementation**

Run: `pytest tests/ontology/test_registry.py -q`

Expected: FAIL importing `OntologyRegistry`.

- [ ] **Step 3: Implement immutable registry records and loader**

Implement frozen `ClassTerm`, `DataPropertyTerm`, `ObjectPropertyTerm`, `NumericConstraint`, and `RuleTerm` dataclasses. `OntologyRegistry.load(path)` parses once, builds mappings keyed by local name, resolves subclass ancestry, datatype-to-Python mappings, inverse properties, facets, cardinalities, and rule annotations, then exposes read-only `MappingProxyType` collections.

- [ ] **Step 4: Run registry and ontology tests**

Run: `pytest tests/ontology -q`

Expected: all tests PASS.

- [ ] **Step 5: Commit the registry**

```bash
git add app/ontology tests/ontology
git commit -m "feat: load ontology into validated runtime registry"
```

### Task 4: Map Every Ontology Class to Pydantic Models

**Files:**
- Create: `app/models/__init__.py`
- Create: `app/models/base.py`
- Create: `app/models/entities.py`
- Create: `app/models/commands.py`
- Create: `app/models/results.py`
- Create: `tests/models/test_entities.py`
- Create: `tests/models/test_ontology_coverage.py`

- [ ] **Step 1: Write failing model and coverage tests**

```python
def test_task_rejects_out_of_range_values() -> None:
    with pytest.raises(ValidationError):
        CodingTask(ontologyId="TASK-1", name="x", completionPercentage=101)


def test_every_business_class_has_a_model(registry: OntologyRegistry) -> None:
    assert registry.business_class_names == set(ENTITY_MODEL_BY_CLASS)


def test_every_public_field_is_an_ontology_property(registry: OntologyRegistry) -> None:
    for model in ENTITY_MODEL_BY_CLASS.values():
        for field in ontology_fields(model):
            assert registry.has_data_property(field.alias or field.name)
```

- [ ] **Step 2: Run tests to verify model modules are missing**

Run: `pytest tests/models -q`

Expected: FAIL importing `app.models.entities`.

- [ ] **Step 3: Implement explicit inheritance models**

Create strict models with `extra="forbid"` and aliases matching ontology local names. Define lifecycle, personnel, project, task, defect, artifact, resource, milestone, priority, severity, and availability enums. Implement all concrete subclasses and `ENTITY_MODEL_BY_CLASS`. Add relationship commands, pagination, `InferenceRequest`, `InferenceResult`, `TraceResult`, `WorkloadResult`, `EfficiencyResult`, `ProjectProgressResult`, and `OntologyErrorResponse`.

- [ ] **Step 4: Run model and ontology tests**

Run: `pytest tests/models tests/ontology -q`

Expected: all tests PASS.

- [ ] **Step 5: Commit typed models**

```bash
git add app/models tests/models
git commit -m "feat: map ontology classes to pydantic models"
```

### Task 5: Add the Allowlisted Neo4j Repository and Initializer

**Files:**
- Create: `app/repositories/__init__.py`
- Create: `app/repositories/graph.py`
- Create: `scripts/init_neo4j.py`
- Create: `tests/repositories/test_graph_queries.py`
- Create: `tests/integration/test_neo4j_repository.py`

- [ ] **Step 1: Write failing query-safety tests**

```python
def test_create_query_uses_only_registry_terms(graph_repository) -> None:
    query, params = graph_repository.build_create(CodingTask(ontologyId="T-1", name="Task"))
    assert "`DevelopmentTask`" in query
    assert "`CodingTask`" in query
    assert params["ontologyId"] == "T-1"


def test_unknown_relationship_is_rejected(graph_repository) -> None:
    with pytest.raises(UnknownOntologyTerm):
        graph_repository.build_link("T-1", "MADE_UP", "P-1")
```

- [ ] **Step 2: Run repository tests and confirm failure**

Run: `pytest tests/repositories/test_graph_queries.py -q`

Expected: FAIL importing `OntologyGraphRepository`.

- [ ] **Step 3: Implement repository primitives**

Implement create, get, paginated list, patch, relationship create/delete, archive, guarded hard-delete, aggregate query execution, and explicit trace query methods. Escape identifiers only after registry lookup and pass all values as Neo4j parameters. The initializer must create the `OntologyEntity.ontologyId` uniqueness constraint, lookup indexes, and ontology metadata nodes/standard RDF-OWL edges from Turtle.

- [ ] **Step 4: Run unit and container-backed integration tests**

Run: `pytest tests/repositories/test_graph_queries.py -q`

Expected: unit tests PASS.

Run with Neo4j available: `pytest tests/integration/test_neo4j_repository.py -q`

Expected: create/read/link/archive/constraint scenarios PASS.

- [ ] **Step 5: Commit graph persistence**

```bash
git add app/repositories/graph.py scripts/init_neo4j.py tests/repositories tests/integration/test_neo4j_repository.py
git commit -m "feat: add ontology-safe neo4j repository"
```

### Task 6: Add the MySQL Idempotency and Audit Ledger

**Files:**
- Create: `app/repositories/ledger.py`
- Create: `alembic.ini`
- Create: `alembic/env.py`
- Create: `alembic/versions/0001_create_operation_ledger.py`
- Create: `tests/repositories/test_ledger.py`

- [ ] **Step 1: Write failing ledger behavior tests**

```python
def test_begin_returns_existing_success_for_duplicate_key(ledger) -> None:
    ledger.begin("key-1", "create_task", "hash")
    ledger.succeed("key-1", "TASK-1")
    result = ledger.begin("key-1", "create_task", "hash")
    assert result.status == "succeeded"
    assert result.result_id == "TASK-1"


def test_same_key_with_different_payload_conflicts(ledger) -> None:
    ledger.begin("key-1", "create_task", "hash-a")
    with pytest.raises(IdempotencyConflict):
        ledger.begin("key-1", "create_task", "hash-b")
```

- [ ] **Step 2: Run the tests and verify failure**

Run: `pytest tests/repositories/test_ledger.py -q`

Expected: FAIL importing the ledger repository.

- [ ] **Step 3: Implement SQLAlchemy tables and Alembic migration**

Define `operation_ledger` with unique `idempotency_key`, operation, payload hash, status, result ID, error JSON, and timestamps. Define `integration_event` with unique source/event ID, payload hash, processing status, and result ID. Implement begin/succeed/fail/get operations with transaction boundaries.

- [ ] **Step 4: Run SQLite unit tests and MySQL migration check**

Run: `pytest tests/repositories/test_ledger.py -q`

Expected: all ledger tests PASS.

Run with MySQL available: `alembic upgrade head && alembic current`

Expected: current revision is `0001`.

- [ ] **Step 5: Commit the ledger**

```bash
git add app/repositories/ledger.py alembic.ini alembic tests/repositories/test_ledger.py
git commit -m "feat: add idempotency and audit ledger"
```

### Task 7: Implement Ontology Axiom Validation and Write Coordination

**Files:**
- Create: `app/core/errors.py`
- Create: `app/ontology/validator.py`
- Create: `app/services/__init__.py`
- Create: `app/services/write_coordinator.py`
- Create: `tests/ontology/test_validator.py`
- Create: `tests/services/test_write_coordinator.py`

- [ ] **Step 1: Write failing constraint tests**

```python
def test_second_active_primary_task_is_rejected(validator, graph) -> None:
    graph.active_primary_tasks.return_value = ["TASK-EXISTING"]
    with pytest.raises(AxiomViolation) as error:
        validator.validate_primary_assignment("PERSON-1", "TASK-NEW")
    assert error.value.axiom_or_rule_id == "AXIOM-SINGLE-ACTIVE-PRIMARY"


def test_daily_hours_above_24_are_rejected(validator, graph) -> None:
    graph.logged_hours_for_day.return_value = 20
    with pytest.raises(AxiomViolation):
        validator.validate_work_log("PERSON-1", date(2026, 7, 17), 5)
```

- [ ] **Step 2: Run tests to confirm missing validator**

Run: `pytest tests/ontology/test_validator.py tests/services/test_write_coordinator.py -q`

Expected: FAIL importing validator/coordinator.

- [ ] **Step 3: Implement mapped validation**

Validate registry term membership, class/property applicability, unique IDs, status enums, numeric facets, time ordering, completion evidence, one task primary assignee, one active primary task per person, and daily work-log total. Implement `WriteCoordinator.execute(idempotency_key, operation, payload, graph_write)` with pending/succeeded/failed ledger transitions and deterministic payload hashing.

- [ ] **Step 4: Run validation and coordination tests**

Run: `pytest tests/ontology/test_validator.py tests/services/test_write_coordinator.py -q`

Expected: all tests PASS.

- [ ] **Step 5: Commit validation flow**

```bash
git add app/core/errors.py app/ontology/validator.py app/services tests/ontology/test_validator.py tests/services
git commit -m "feat: enforce ontology axioms on writes"
```

### Task 8: Deliver Personnel, Project, Task, and Relationship CRUD

**Files:**
- Create: `app/services/resources.py`
- Create: `app/api/__init__.py`
- Create: `app/api/dependencies.py`
- Create: `app/api/personnel.py`
- Create: `app/api/projects.py`
- Create: `app/api/tasks.py`
- Create: `app/api/router.py`
- Modify: `app/main.py`
- Create: `tests/api/test_resource_crud.py`
- Create: `tests/api/test_task_relationships.py`

- [ ] **Step 1: Write failing CRUD and relationship API tests**

Cover create/get/list/patch/archive for personnel, projects, and tasks. Assert task relationship endpoints create only `primaryAssignedTo`, `assignedTo`, `reviews`, `dependsOn`, `blocks`, `requiresResource`, and `targetsMilestone`. Assert a second active primary assignment returns 409 with `AXIOM-SINGLE-ACTIVE-PRIMARY`.

- [ ] **Step 2: Run API tests and confirm 404/import failures**

Run: `pytest tests/api/test_resource_crud.py tests/api/test_task_relationships.py -q`

Expected: FAIL because routes are absent.

- [ ] **Step 3: Implement thin routes and resource service**

Routes parse explicit models and require `Idempotency-Key` for writes. `OntologyResourceService` resolves the model class, invokes validator and coordinator, and delegates graph operations. Return 201 for creates, 200 for reads/updates, 204 for successful unlinked hard delete, and an archived entity for linked delete requests.

- [ ] **Step 4: Run CRUD tests**

Run: `pytest tests/api/test_resource_crud.py tests/api/test_task_relationships.py -q`

Expected: all tests PASS.

- [ ] **Step 5: Commit core CRUD**

```bash
git add app/api app/services/resources.py app/main.py tests/api
git commit -m "feat: add ontology-driven core CRUD API"
```

### Task 9: Deliver Artifact Upload and Work-Log CRUD

**Files:**
- Create: `app/services/artifacts.py`
- Create: `app/api/artifacts.py`
- Create: `app/api/work_logs.py`
- Modify: `app/api/router.py`
- Create: `tests/api/test_artifacts.py`
- Create: `tests/api/test_work_logs.py`

- [ ] **Step 1: Write failing upload and work-log tests**

Assert multipart upload stores a file, computes SHA-256, creates the requested declared artifact subclass, and links it with `createdBy` and `belongsToProject`. Assert a work log creates a `WorkLog` artifact linked by `createdBy` and `recordsWorkFor`; reject single or cumulative daily hours over 24.

- [ ] **Step 2: Run tests and confirm missing routes**

Run: `pytest tests/api/test_artifacts.py tests/api/test_work_logs.py -q`

Expected: FAIL because endpoints are absent.

- [ ] **Step 3: Implement streaming uploads and work-log orchestration**

Stream uploads in bounded chunks, enforce `max_upload_bytes`, write under a generated safe filename, compute SHA-256 while writing, and delete partial files on failure. Treat `WorkLog` as a concrete `DevelopmentArtifact`; do not create a separate graph label outside the ontology hierarchy.

- [ ] **Step 4: Run artifact and work-log tests**

Run: `pytest tests/api/test_artifacts.py tests/api/test_work_logs.py -q`

Expected: all tests PASS.

- [ ] **Step 5: Commit artifact workflows**

```bash
git add app/services/artifacts.py app/api/artifacts.py app/api/work_logs.py app/api/router.py tests/api
git commit -m "feat: add ontology artifacts and work logs"
```

### Task 10: Implement the Ten Configurable SWRL Rule Mappings

**Files:**
- Create: `app/ontology/rules.py`
- Create: `app/services/inference.py`
- Create: `app/api/inference.py`
- Modify: `app/api/router.py`
- Create: `tests/ontology/test_rule_catalog.py`
- Create: `tests/services/test_inference.py`
- Create: `tests/api/test_inference.py`

- [ ] **Step 1: Write failing rule catalog tests**

```python
EXPECTED_MAPPERS = {
    "weekly_overload", "parallel_primary_tasks", "overdue_task",
    "blocked_task", "missing_resource", "low_coverage",
    "high_defect_density", "milestone_risk", "missing_review",
    "high_efficiency",
}

def test_enabled_rules_have_exactly_one_mapper(rule_catalog) -> None:
    assert rule_catalog.enabled_mapping_keys == EXPECTED_MAPPERS
    rule_catalog.assert_complete()
```

Add parameterized service tests for all ten rule IDs with positive and negative fixtures. Verify threshold values come from Turtle annotations rather than route constants.

- [ ] **Step 2: Run tests and confirm missing rule engine**

Run: `pytest tests/ontology/test_rule_catalog.py tests/services/test_inference.py -q`

Expected: FAIL importing rule catalog/inference service.

- [ ] **Step 3: Implement catalog, mappers, service, and endpoint**

Each mapper receives `RuleTerm`, scope IDs, and `as_of`, then returns a parameterized Cypher query and params. Normalize hits to `InferenceResult`. When `persist=true`, materialize `WorkloadWarning`, `TaskRiskAssessment`, `QualityAssessment`, or `EfficiencyMetric` with a deterministic ID and `evidencedByArtifact`/`belongsToProject` links.

- [ ] **Step 4: Run all rule tests**

Run: `pytest tests/ontology/test_rule_catalog.py tests/services/test_inference.py tests/api/test_inference.py -q`

Expected: all ten rules and API persistence modes PASS.

- [ ] **Step 5: Commit inference**

```bash
git add app/ontology/rules.py app/services/inference.py app/api/inference.py app/api/router.py tests/ontology/test_rule_catalog.py tests/services/test_inference.py tests/api/test_inference.py
git commit -m "feat: execute configurable SWRL rule mappings"
```

### Task 11: Implement Workload, Trace, Efficiency, Progress, and Risk Analytics

**Files:**
- Create: `app/services/analytics.py`
- Create: `app/api/analytics.py`
- Modify: `app/api/router.py`
- Create: `tests/services/test_analytics.py`
- Create: `tests/api/test_analytics.py`

- [ ] **Step 1: Write failing ontology-path analytics tests**

Use a repository spy and assert each service calls a named graph aggregate/trace method and never a ledger method. Fixtures must verify personnel trace includes projects, tasks, commits, defects, reviews, and work logs; workload sums graph work-log hours; efficiency aggregates code lines, fixed defects, delivered tasks, coverage, and on-time rate; project progress and task risks traverse ontology relations.

- [ ] **Step 2: Run analytics tests and confirm missing service**

Run: `pytest tests/services/test_analytics.py tests/api/test_analytics.py -q`

Expected: FAIL importing analytics service/routes.

- [ ] **Step 3: Implement explicit graph query methods and response assembly**

Add repository methods with fixed, reviewed Cypher paths using only declared labels and relationships. Services shape results into the response models without performing SQL reads. Add the seven analytics/inference-warning routes specified in design section 8.

- [ ] **Step 4: Run analytics tests**

Run: `pytest tests/services/test_analytics.py tests/api/test_analytics.py -q`

Expected: all tests PASS and the ledger spy has zero calls.

- [ ] **Step 5: Commit analytics**

```bash
git add app/repositories/graph.py app/services/analytics.py app/api/analytics.py app/api/router.py tests/services/test_analytics.py tests/api/test_analytics.py
git commit -m "feat: add ontology graph analytics and trace"
```

### Task 12: Implement Git and Jira Ontology Adapters

**Files:**
- Create: `app/integrations/__init__.py`
- Create: `app/integrations/git.py`
- Create: `app/integrations/jira.py`
- Create: `app/api/integrations.py`
- Modify: `app/api/router.py`
- Create: `tests/fixtures/git_push.json`
- Create: `tests/fixtures/git_merge_request.json`
- Create: `tests/fixtures/jira_issue.json`
- Create: `tests/integrations/test_git.py`
- Create: `tests/integrations/test_jira.py`
- Create: `tests/api/test_integrations.py`

- [ ] **Step 1: Write failing adapter mapping tests**

Assert Git push maps commits to `CodeCommit`, merge requests to `MergeRequest`, reviews to `ReviewRecord`, and declared relations only. Assert Jira issue types map to existing task/defect subclasses. Assert source/event ID/payload hash produces stable idempotency and repeated delivery returns the original result.

- [ ] **Step 2: Run adapter tests and confirm missing modules**

Run: `pytest tests/integrations tests/api/test_integrations.py -q`

Expected: FAIL importing adapters/routes.

- [ ] **Step 3: Implement pure payload mappers and integration service**

Pure mappers return typed ontology entity and relationship commands. The route/service validates every mapped term through the registry, records the integration event in MySQL, then uses `WriteCoordinator` for graph writes. Unknown external issue types return 422 instead of inventing a class.

- [ ] **Step 4: Run integration adapter tests**

Run: `pytest tests/integrations tests/api/test_integrations.py -q`

Expected: all mapping and idempotency tests PASS.

- [ ] **Step 5: Commit adapters**

```bash
git add app/integrations app/api/integrations.py app/api/router.py tests/fixtures tests/integrations tests/api/test_integrations.py
git commit -m "feat: map Git and Jira events to ontology facts"
```

### Task 13: Complete Error Handling, Metadata, and Startup Validation

**Files:**
- Modify: `app/core/errors.py`
- Create: `app/api/ontology.py`
- Modify: `app/api/router.py`
- Modify: `app/main.py`
- Create: `tests/api/test_errors.py`
- Create: `tests/api/test_ontology_metadata.py`
- Create: `tests/test_startup.py`

- [ ] **Step 1: Write failing response and startup tests**

Assert 422, 404, 409, and 503 responses use `OntologyErrorResponse`. Assert `/v1/ontology/metadata` exposes class/property/rule counts and `/v1/ontology/validate` returns resolved terms/violations. Assert startup fails when a model field or enabled mapping key is absent from the ontology.

- [ ] **Step 2: Run tests and confirm missing behavior**

Run: `pytest tests/api/test_errors.py tests/api/test_ontology_metadata.py tests/test_startup.py -q`

Expected: FAIL on missing handlers/routes/startup validation.

- [ ] **Step 3: Implement exception handlers and lifespan checks**

Register handlers for Pydantic request errors, `UnknownOntologyTerm`, `EntityNotFound`, `AxiomViolation`, `IdempotencyConflict`, and storage availability errors. Lifespan loads the registry, asserts model and mapper coverage, initializes drivers, and closes resources on shutdown.

- [ ] **Step 4: Run startup and error tests**

Run: `pytest tests/api/test_errors.py tests/api/test_ontology_metadata.py tests/test_startup.py -q`

Expected: all tests PASS.

- [ ] **Step 5: Commit operational API behavior**

```bash
git add app/core/errors.py app/api/ontology.py app/api/router.py app/main.py tests/api/test_errors.py tests/api/test_ontology_metadata.py tests/test_startup.py
git commit -m "feat: validate ontology contracts at API startup"
```

### Task 14: Containerize and Prove End-to-End Acceptance

**Files:**
- Create: `Dockerfile`
- Create: `docker-compose.yml`
- Create: `.dockerignore`
- Create: `scripts/entrypoint.sh`
- Create: `tests/acceptance/test_lifecycle.py`
- Create: `examples/requests.http`
- Create: `examples/inference-fixture.json`
- Create: `README.md`

- [ ] **Step 1: Write the failing acceptance lifecycle**

The test creates a project, person, coding task, primary assignment, code artifact, defect, review, work log, dependency/resource state, then verifies overload conflict, trace completeness, project progress, risk inference, efficiency output, and duplicate Git/Jira delivery. Mark it `acceptance` and read the API URL from `TEST_API_URL`.

- [ ] **Step 2: Build and start the stack**

Run: `docker compose up --build -d`

Expected: API, Neo4j, and MySQL containers become healthy; entrypoint applies Alembic and ontology initialization exactly once.

- [ ] **Step 3: Run acceptance and full test suites**

Run: `TEST_API_URL=http://127.0.0.1:8000 pytest tests/acceptance/test_lifecycle.py -q`

Expected: acceptance test PASS.

Run: `pytest -q`

Expected: all non-container unit/API tests PASS.

- [ ] **Step 4: Add reproducible documentation and request examples**

Document prerequisites, environment variables, `docker compose up --build`, schema initialization, `/docs`, all requested curl/HTTP examples, rule threshold editing, inference fixture usage, test commands, upload storage, Git/Jira payload contracts, and the explicit Neo4j/MySQL source-of-truth boundary.

- [ ] **Step 5: Verify documentation commands and service health**

Run: `curl --fail http://127.0.0.1:8000/health && curl --fail http://127.0.0.1:8000/v1/ontology/metadata`

Expected: health is `ok`; metadata reports seven top-level classes and ten enabled rules.

- [ ] **Step 6: Commit the runnable system**

```bash
git add Dockerfile docker-compose.yml .dockerignore scripts/entrypoint.sh tests/acceptance examples README.md
git commit -m "feat: deliver runnable ontology management system"
```

### Task 15: Final Contract and Regression Verification

**Files:**
- Modify only files required to fix failures discovered by the commands below.

- [ ] **Step 1: Run formatting and static checks**

Run: `ruff check . && ruff format --check . && mypy app`

Expected: all commands exit 0.

- [ ] **Step 2: Run ontology and model contract tests separately**

Run: `pytest tests/ontology tests/models -q`

Expected: all contract tests PASS, including seven top-level classes, all concrete model mappings, property coverage, and ten rule mappings.

- [ ] **Step 3: Run the complete stack test**

Run: `docker compose up --build -d && TEST_API_URL=http://127.0.0.1:8000 pytest -q`

Expected: the entire suite PASSes with no skipped acceptance criteria.

- [ ] **Step 4: Inspect service logs and shutdown cleanly**

Run: `docker compose logs --no-color api neo4j mysql`

Expected: no traceback, ontology mapping error, failed migration, or repeated initializer failure.

Run: `docker compose down`

Expected: containers stop cleanly while named data volumes remain available.

- [ ] **Step 5: Commit any verification fixes**

```bash
git add -A
git commit -m "fix: resolve final ontology contract regressions"
```

Skip this commit only when `git status --short` is empty.
