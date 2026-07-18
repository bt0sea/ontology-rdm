# Ontology RDM Frontend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and ship a responsive, ontology-driven React frontend for the existing R&D lifecycle API, with manager and developer workspaces and complete supported business workflows.

**Architecture:** A Vite-built React application lives in `frontend/`, consumes the same-origin FastAPI API through a typed client, and treats Neo4j-backed endpoints as the only business fact source. FastAPI serves the production SPA and the existing Docker image builds both Node and Python stages without adding another runtime service.

**Tech Stack:** React, TypeScript, Vite, React Router, TanStack Query, React Hook Form, Zod, Recharts, Lucide React, Vitest, React Testing Library, Playwright, FastAPI, Pytest, Docker Compose.

---

## File Map

- `app/api/ontology.py`: serialize the OWL registry as a frontend-readable ontology catalog.
- `app/main.py`: mount the built SPA without shadowing `/v1`, `/docs`, `/openapi.json`, or `/health`.
- `frontend/src/api/`: typed HTTP client, query functions, error parsing, and idempotency keys.
- `frontend/src/ontology/`: ontology catalog types and helpers; no hand-written business relationship lists.
- `frontend/src/app/`: router, query provider, role context, and responsive shell.
- `frontend/src/components/`: reusable table, drawer, dialog, status, metrics, and semantic path components.
- `frontend/src/features/`: page-level feature modules grouped by backend capability.
- `frontend/src/styles/`: blueprint visual tokens, global layout, and component styles.
- `frontend/e2e/`: manager, developer, and responsive Playwright flows.
- `Dockerfile`: Node builder plus existing Python runtime.
- `README.md`: frontend development, production, role switching, and verification commands.

## Task 1: Expose The Ontology Catalog

**Files:**
- Modify: `tests/api/test_ontology_metadata.py`
- Modify: `app/api/ontology.py`

- [ ] **Step 1: Add a failing API contract test**

```python
def test_metadata_exposes_frontend_catalog() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    client = TestClient(create_app(run_lifespan=False, registry=registry))

    body = client.get("/v1/ontology/metadata").json()

    coding_task = next(item for item in body["classes"] if item["name"] == "CodingTask")
    primary = next(item for item in body["objectProperties"] if item["name"] == "primaryAssignedTo")
    planned_hours = next(item for item in body["dataProperties"] if item["name"] == "plannedHours")
    overload = next(item for item in body["rules"] if item["ruleId"] == "RDM-R001")
    assert coding_task["topClass"] == "DevelopmentTask"
    assert primary["domain"] == "DevelopmentTask"
    assert planned_hours["minimum"] == 0
    assert overload["mappingKey"] == "weekly_overload"
```

- [ ] **Step 2: Verify the contract test fails**

Run: `.venv/bin/python -m pytest tests/api/test_ontology_metadata.py::test_metadata_exposes_frontend_catalog -q`

Expected: FAIL because `classes` is absent.

- [ ] **Step 3: Serialize registry terms in deterministic order**

Add pure helpers to `app/api/ontology.py` and include their output in `ontology_metadata`:

```python
def _class_catalog(registry: OntologyRegistry) -> list[dict[str, Any]]:
    return [
        {
            "name": term.name,
            "iri": str(term.iri),
            "parents": list(term.parents),
            "topClass": term.top_class,
            "label": term.label,
        }
        for term in sorted(registry.classes.values(), key=lambda item: item.name)
        if term.top_class in TOP_CLASSES
    ]


def _object_property_catalog(registry: OntologyRegistry) -> list[dict[str, Any]]:
    return [
        {
            "name": term.name,
            "iri": str(term.iri),
            "domain": term.domain,
            "range": term.range,
            "inverse": term.inverse,
            "functional": term.functional,
            "irreflexive": term.irreflexive,
        }
        for term in sorted(registry.object_properties.values(), key=lambda item: item.name)
    ]
```

Add the remaining deterministic serializers with the registry field names preserved in the API contract:

```python
def _data_property_catalog(registry: OntologyRegistry) -> list[dict[str, Any]]:
    return [
        {
            "name": term.name,
            "iri": str(term.iri),
            "domain": term.domain,
            "range": term.range,
            "pythonType": term.python_type.__name__,
            "functional": term.functional,
            "minimum": term.minimum,
            "maximum": term.maximum,
        }
        for term in sorted(registry.data_properties.values(), key=lambda item: item.name)
    ]


def _rule_catalog(registry: OntologyRegistry) -> list[dict[str, Any]]:
    return [
        {
            "ruleId": term.rule_id,
            "iri": str(term.iri),
            "mappingKey": term.mapping_key,
            "enabled": term.enabled,
            "severity": term.severity,
            "threshold": term.threshold,
            "secondaryThreshold": term.secondary_threshold,
            "tertiaryThreshold": term.tertiary_threshold,
            "windowDays": term.window_days,
        }
        for term in sorted(registry.rules.values(), key=lambda item: item.rule_id)
    ]
```

Return `classes`, `objectProperties`, `dataProperties`, and `rules` alongside the existing counts.

- [ ] **Step 4: Verify backend catalog and full Python suite**

Run: `.venv/bin/python -m pytest tests/api/test_ontology_metadata.py -q`

Expected: all ontology API tests PASS.

Run: `.venv/bin/python -m pytest -q`

Expected: all Python tests PASS, with acceptance skipped when no live URL is supplied.

- [ ] **Step 5: Commit the catalog**

```bash
git add app/api/ontology.py tests/api/test_ontology_metadata.py
git commit -m "feat: expose ontology catalog metadata"
```

## Task 2: Scaffold The Typed Frontend

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/tsconfig.app.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/index.html`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/vite-env.d.ts`
- Create: `frontend/src/test/setup.ts`
- Create: `frontend/src/api/types.ts`
- Create: `frontend/src/api/client.ts`
- Create: `frontend/src/api/client.test.ts`

- [ ] **Step 1: Create package and compiler configuration**

Use scripts with exact verification entry points:

```json
{
  "name": "ontology-rdm-frontend",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite --host 0.0.0.0",
    "build": "tsc -b && vite build",
    "typecheck": "tsc -b --pretty false",
    "test": "vitest run",
    "test:watch": "vitest",
    "e2e": "playwright test"
  },
  "dependencies": {
    "@fontsource/barlow-semi-condensed": "^5.2.0",
    "@fontsource/ibm-plex-mono": "^5.2.0",
    "@fontsource/ibm-plex-sans": "^5.2.0",
    "@hookform/resolvers": "^5.0.0",
    "@tanstack/react-query": "^5.80.0",
    "lucide-react": "^0.540.0",
    "react": "^19.1.0",
    "react-dom": "^19.1.0",
    "react-hook-form": "^7.62.0",
    "react-router-dom": "^7.8.0",
    "recharts": "^3.1.0",
    "zod": "^4.0.0"
  },
  "devDependencies": {
    "@playwright/test": "^1.54.0",
    "@testing-library/jest-dom": "^6.6.0",
    "@testing-library/react": "^16.3.0",
    "@testing-library/user-event": "^14.6.0",
    "@types/react": "^19.1.0",
    "@types/react-dom": "^19.1.0",
    "@vitejs/plugin-react": "^4.6.0",
    "jsdom": "^26.1.0",
    "typescript": "^5.8.0",
    "vite": "^7.0.0",
    "vitest": "^3.2.0"
  }
}
```

Configure Vite to proxy `/v1`, `/health`, and `/openapi.json` to `http://127.0.0.1:8000`, use JSDOM for tests, and emit production files to `dist/`.

- [ ] **Step 2: Write failing API client tests**

```ts
it("adds an idempotency key to business writes", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("{}", { status: 201 })));
  await apiRequest("/v1/tasks", { method: "POST", body: { ontologyClass: "CodingTask" } });
  const [, init] = vi.mocked(fetch).mock.calls[0];
  expect(new Headers(init?.headers).get("Idempotency-Key")).toMatch(/^ui-/);
});

it("preserves ontology error details", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({
    code: "ONTOLOGY_AXIOM_VIOLATION",
    message: "single primary task",
    ontologyTerm: "primaryAssignedTo",
    axiomOrRuleId: "AXIOM-SINGLE-ACTIVE-PRIMARY",
    details: {},
  }), { status: 409, headers: { "Content-Type": "application/json" } })));
  await expect(apiRequest("/v1/tasks/T-1/relationships", { method: "POST", body: {} }))
    .rejects.toMatchObject({ axiomOrRuleId: "AXIOM-SINGLE-ACTIVE-PRIMARY", status: 409 });
});
```

- [ ] **Step 3: Verify API tests fail**

Run: `cd frontend && npm install && npm test -- src/api/client.test.ts`

Expected: FAIL because `apiRequest` does not exist.

- [ ] **Step 4: Implement the typed API client**

`apiRequest<T>` must JSON-encode plain bodies, leave `FormData` untouched, generate `ui-${crypto.randomUUID()}` for POST/PATCH/DELETE under `/v1` except integration endpoints, and throw an `ApiError` containing `status`, `code`, `message`, `ontologyTerm`, `axiomOrRuleId`, and `details`.

Define shared API types for page responses, ontology catalog entries, domain error bodies, inference results, analytics results, and the supported entity base fields.

- [ ] **Step 5: Verify tests, typecheck, and build**

Run: `cd frontend && npm test -- src/api/client.test.ts && npm run typecheck && npm run build`

Expected: API tests PASS, TypeScript exits 0, and `frontend/dist/index.html` exists.

- [ ] **Step 6: Commit the scaffold**

```bash
git add frontend
git commit -m "feat: scaffold typed React frontend"
```

## Task 3: Build The Blueprint App Shell And Role Context

**Files:**
- Create: `frontend/src/app/App.tsx`
- Create: `frontend/src/app/router.tsx`
- Create: `frontend/src/app/providers.tsx`
- Create: `frontend/src/app/role-context.tsx`
- Create: `frontend/src/app/role-context.test.tsx`
- Create: `frontend/src/components/layout/AppShell.tsx`
- Create: `frontend/src/components/layout/RoleSwitcher.tsx`
- Create: `frontend/src/styles/tokens.css`
- Create: `frontend/src/styles/global.css`
- Create: `frontend/src/styles/shell.css`

- [ ] **Step 1: Write failing role-switch tests**

```tsx
it("requires a personnel selection in developer mode", async () => {
  render(<RoleProvider><RoleProbe /></RoleProvider>);
  await userEvent.click(screen.getByRole("button", { name: "研发人员" }));
  expect(screen.getByLabelText("当前研发人员")).toBeVisible();
  expect(screen.getByText("请选择人员以进入个人工作台")).toBeVisible();
});

it("restores the selected role and personnel", () => {
  localStorage.setItem("rdm-role", JSON.stringify({ mode: "developer", personnelId: "P-1" }));
  render(<RoleProvider><RoleProbe /></RoleProvider>);
  expect(screen.getByTestId("role-state")).toHaveTextContent("developer:P-1");
});
```

- [ ] **Step 2: Verify role tests fail**

Run: `cd frontend && npm test -- src/app/role-context.test.tsx`

Expected: FAIL because role context and switcher are absent.

- [ ] **Step 3: Implement providers and responsive shell**

Create a role state union:

```ts
export type RoleState =
  | { mode: "manager"; personnelId: null }
  | { mode: "developer"; personnelId: string | null };
```

Persist it under `rdm-role`. Use a segmented control for mode selection and a personnel `<select>` populated from `/v1/personnel`. Add desktop navigation for workbench, projects, tasks, personnel, artifacts, work logs, inference, trace, and ontology/integrations. Add mobile bottom navigation for workbench, tasks, work logs, artifacts, and more.

Define the exact visual tokens from the approved design: blueprint blue `#146ca4`, graphite `#25333d`, ontology teal `#1f8a83`, risk vermilion `#d95645`, frost `#f5f8fa`, rule line `#cfdce4`. Import packaged Barlow Semi Condensed, IBM Plex Sans, and IBM Plex Mono fonts.

- [ ] **Step 4: Verify shell tests and responsive CSS**

Run: `cd frontend && npm test -- src/app/role-context.test.tsx && npm run typecheck`

Expected: role tests PASS and TypeScript exits 0.

- [ ] **Step 5: Commit the shell**

```bash
git add frontend/src/app frontend/src/components/layout frontend/src/styles frontend/src/main.tsx
git commit -m "feat: add dual-role application shell"
```

## Task 4: Add Ontology-Driven Shared Components

**Files:**
- Create: `frontend/src/api/ontology.ts`
- Create: `frontend/src/ontology/catalog.ts`
- Create: `frontend/src/ontology/catalog.test.ts`
- Create: `frontend/src/components/data/DataTable.tsx`
- Create: `frontend/src/components/data/StatusBadge.tsx`
- Create: `frontend/src/components/data/MetricPanel.tsx`
- Create: `frontend/src/components/ontology/OntologySelect.tsx`
- Create: `frontend/src/components/ontology/SemanticPath.tsx`
- Create: `frontend/src/components/feedback/ApiErrorNotice.tsx`
- Create: `frontend/src/components/feedback/ConfirmDialog.tsx`
- Create: `frontend/src/components/feedback/EmptyState.tsx`
- Create: `frontend/src/components/feedback/Skeleton.tsx`
- Create: `frontend/src/components/feedback/ToastProvider.tsx`
- Create: `frontend/src/components/feedback/shared-components.test.tsx`

- [ ] **Step 1: Write failing ontology filtering tests**

```ts
it("returns only relationships compatible with a task subject", () => {
  const catalog = makeCatalog({
    objectProperties: [
      { name: "primaryAssignedTo", domain: "DevelopmentTask", range: "ResearchPersonnel" },
      { name: "createdBy", domain: "DevelopmentArtifact", range: "ResearchPersonnel" },
    ],
  });
  expect(relationshipsFor(catalog, "CodingTask").map((item) => item.name))
    .toEqual(["primaryAssignedTo"]);
});
```

- [ ] **Step 2: Verify shared-component tests fail**

Run: `cd frontend && npm test -- src/ontology/catalog.test.ts src/components/feedback/shared-components.test.tsx`

Expected: FAIL because ontology helpers and shared components are absent.

- [ ] **Step 3: Implement catalog inheritance and shared controls**

Resolve compatibility by walking `parents` from the selected concrete Class until its top Class. Never keep a fallback list of business relationships. `OntologySelect` must accept a top Class or domain/range pair and render only catalog-compatible values.

`DataTable` must provide stable column widths, pagination, a loading skeleton, empty state, and row action slots. `ApiErrorNotice` must render `message`, `ontologyTerm`, and `axiomOrRuleId` with monospace identifiers. `SemanticPath` must render ordered nodes and relationship labels with overflow scrolling on narrow viewports.

- [ ] **Step 4: Verify shared components**

Run: `cd frontend && npm test -- src/ontology/catalog.test.ts src/components/feedback/shared-components.test.tsx && npm run typecheck`

Expected: all selected tests PASS.

- [ ] **Step 5: Commit shared components**

```bash
git add frontend/src/api/ontology.ts frontend/src/ontology frontend/src/components
git commit -m "feat: add ontology-driven UI components"
```

## Task 5: Implement Manager And Developer Workbenches

**Files:**
- Create: `frontend/src/api/analytics.ts`
- Create: `frontend/src/api/entities.ts`
- Create: `frontend/src/features/workbench/WorkbenchPage.tsx`
- Create: `frontend/src/features/workbench/ManagerWorkbench.tsx`
- Create: `frontend/src/features/workbench/DeveloperWorkbench.tsx`
- Create: `frontend/src/features/workbench/ProcessingQueue.tsx`
- Create: `frontend/src/features/workbench/FocusPanel.tsx`
- Create: `frontend/src/features/workbench/QuickActions.tsx`
- Create: `frontend/src/features/workbench/workbench.test.tsx`
- Create: `frontend/src/styles/workbench.css`

- [ ] **Step 1: Write failing workspace-composition tests**

```tsx
it("shows organization risk and project focus for managers", async () => {
  renderApp("/", { role: { mode: "manager", personnelId: null } });
  expect(await screen.findByRole("heading", { name: "研发运行中心" })).toBeVisible();
  expect(screen.getByText("需要处理")).toBeVisible();
  expect(screen.getByText("团队负荷与交付")).toBeVisible();
});

it("shows personal tasks and work-log action for developers", async () => {
  renderApp("/", { role: { mode: "developer", personnelId: "P-1" } });
  expect(await screen.findByText("我的任务")).toBeVisible();
  expect(screen.getByRole("link", { name: "填报工时" })).toHaveAttribute("href", "/work-logs/new");
});
```

- [ ] **Step 2: Verify workbench tests fail**

Run: `cd frontend && npm test -- src/features/workbench/workbench.test.tsx`

Expected: FAIL because the workbench feature is absent.

- [ ] **Step 3: Implement role-aware query composition**

Manager mode queries personnel, projects, task risks, and inference warnings. For each visible project, query progress through `/v1/analytics/projects/{id}/progress`. Developer mode queries the selected personnel's workload, efficiency, and trace. Render values from responses without recalculating risk, completion, workload, or quality rules.

The first grid row must contain a processing queue and a focus panel. Quick actions link to task creation, work-log entry, artifact upload, and inference. Recharts may visualize response values but must not synthesize missing historical data.

- [ ] **Step 4: Verify workbench behavior**

Run: `cd frontend && npm test -- src/features/workbench/workbench.test.tsx && npm run typecheck`

Expected: manager and developer workbench tests PASS.

- [ ] **Step 5: Commit workbenches**

```bash
git add frontend/src/api frontend/src/features/workbench frontend/src/styles/workbench.css frontend/src/app/router.tsx
git commit -m "feat: add manager and developer workbenches"
```

## Task 6: Implement Personnel, Project, And Task Management

**Files:**
- Create: `frontend/src/features/entities/EntityListPage.tsx`
- Create: `frontend/src/features/entities/EntityDrawer.tsx`
- Create: `frontend/src/features/entities/entity-schemas.ts`
- Create: `frontend/src/features/entities/entity-schemas.test.ts`
- Create: `frontend/src/features/personnel/PersonnelPage.tsx`
- Create: `frontend/src/features/personnel/PersonnelDetailPage.tsx`
- Create: `frontend/src/features/projects/ProjectsPage.tsx`
- Create: `frontend/src/features/projects/ProjectDetailPage.tsx`
- Create: `frontend/src/features/tasks/TasksPage.tsx`
- Create: `frontend/src/features/tasks/TaskDetailPage.tsx`
- Create: `frontend/src/features/tasks/TaskRelationshipDialog.tsx`
- Create: `frontend/src/features/tasks/task-relationship.test.tsx`
- Create: `frontend/src/styles/entities.css`

- [ ] **Step 1: Write failing schema and relationship tests**

```ts
it("keeps ontology identity immutable in patch payloads", () => {
  expect(toEntityPatch({ ontologyId: "T-1", ontologyClass: "CodingTask", name: "Changed" }))
    .toEqual({ properties: { name: "Changed" } });
});
```

```tsx
it("surfaces the single-primary-task axiom", async () => {
  server.use(primaryRelationshipConflictHandler());
  render(<TaskRelationshipDialog taskId="T-2" open onClose={vi.fn()} />);
  await chooseRelationshipAndSubmit("primaryAssignedTo", "P-1");
  expect(await screen.findByText("AXIOM-SINGLE-ACTIVE-PRIMARY")).toBeVisible();
});
```

- [ ] **Step 2: Verify entity-management tests fail**

Run: `cd frontend && npm test -- src/features/entities/entity-schemas.test.ts src/features/tasks/task-relationship.test.tsx`

Expected: FAIL because forms and relationship dialogs are absent.

- [ ] **Step 3: Implement shared entity forms and CRUD pages**

Build Zod schemas from the supported OpenAPI fields for personnel, projects, and tasks. The concrete Class selector uses ontology catalog entries under the required top Class. Create requests include `ontologyClass`, `ontologyId`, and `name`; patch requests contain only changed data properties under `{ properties }` and never send identity fields.

List pages provide current-page text/status filters, pagination, refresh, edit, and archive. Personnel detail queries workload, efficiency, and trace. Project detail queries progress. Task detail provides ontology-compatible relationship creation/removal and the global task-risk list.

Developer mode must make personnel management read-only. Manager mode exposes all supported writes.

- [ ] **Step 4: Verify entity workflows**

Run: `cd frontend && npm test -- src/features/entities src/features/tasks && npm run typecheck`

Expected: schema and relationship tests PASS.

- [ ] **Step 5: Commit core CRUD**

```bash
git add frontend/src/features/entities frontend/src/features/personnel frontend/src/features/projects frontend/src/features/tasks frontend/src/styles/entities.css frontend/src/app/router.tsx
git commit -m "feat: add ontology entity management"
```

## Task 7: Implement Artifacts And Work Logs

**Files:**
- Create: `frontend/src/api/uploads.ts`
- Create: `frontend/src/features/artifacts/ArtifactsPage.tsx`
- Create: `frontend/src/features/artifacts/ArtifactUploadDrawer.tsx`
- Create: `frontend/src/features/artifacts/artifact-upload.test.tsx`
- Create: `frontend/src/features/worklogs/WorkLogsPage.tsx`
- Create: `frontend/src/features/worklogs/WorkLogDrawer.tsx`
- Create: `frontend/src/features/worklogs/work-log.test.tsx`

- [ ] **Step 1: Write failing multipart and work-log tests**

```tsx
it("submits ontology metadata and associations as multipart fields", async () => {
  render(<ArtifactUploadDrawer open onClose={vi.fn()} />);
  await fillArtifactUpload({ className: "CodeCommit", personId: "P-1", taskId: "T-1", projectId: "PRJ-1" });
  await userEvent.upload(screen.getByLabelText("文件"), new File(["print('rdm')"], "service.py"));
  await userEvent.click(screen.getByRole("button", { name: "上传产出" }));
  expect(uploadSpy).toHaveBeenCalledWith(expect.objectContaining({ personId: "P-1", taskId: "T-1" }));
});

it("locks personnel to the active developer", () => {
  renderWorkLogDrawer({ mode: "developer", personnelId: "P-1" });
  expect(screen.getByLabelText("研发人员")).toBeDisabled();
  expect(screen.getByLabelText("研发人员")).toHaveValue("P-1");
});
```

- [ ] **Step 2: Verify artifact and work-log tests fail**

Run: `cd frontend && npm test -- src/features/artifacts src/features/worklogs`

Expected: FAIL because drawers and upload adapter are absent.

- [ ] **Step 3: Implement artifacts and work logs**

Artifact upload builds `FormData` with `metadata`, `file`, `personId`, `taskId`, and `projectId` exactly as the API expects. Structured artifact CRUD reuses `EntityDrawer`. Work-log creation sends `{ workLog, personId, taskId, projectId }`; work-log patch sends only editable data properties.

Render file hash and ontology IDs in IBM Plex Mono. Show the backend axiom/rule identifier for daily-hours or association violations.

- [ ] **Step 4: Verify daily workflows**

Run: `cd frontend && npm test -- src/features/artifacts src/features/worklogs && npm run typecheck`

Expected: selected tests PASS.

- [ ] **Step 5: Commit daily workflows**

```bash
git add frontend/src/api/uploads.ts frontend/src/features/artifacts frontend/src/features/worklogs frontend/src/app/router.tsx
git commit -m "feat: add artifact and work-log workflows"
```

## Task 8: Implement Inference, Trace, Ontology, And Integrations

**Files:**
- Create: `frontend/src/api/inference.ts`
- Create: `frontend/src/api/integrations.ts`
- Create: `frontend/src/features/inference/InferencePage.tsx`
- Create: `frontend/src/features/inference/InferenceResultList.tsx`
- Create: `frontend/src/features/inference/inference.test.tsx`
- Create: `frontend/src/features/trace/TracePage.tsx`
- Create: `frontend/src/features/trace/TraceSections.tsx`
- Create: `frontend/src/features/trace/trace.test.tsx`
- Create: `frontend/src/features/system/OntologyPage.tsx`
- Create: `frontend/src/features/system/IntegrationsPage.tsx`
- Create: `frontend/src/features/system/integrations.test.tsx`

- [ ] **Step 1: Write failing inference and trace tests**

```tsx
it("submits selected ontology rule ids and renders evidence", async () => {
  render(<InferencePage />);
  await userEvent.click(screen.getByLabelText("RDM-R003"));
  await userEvent.click(screen.getByRole("button", { name: "执行推理" }));
  expect(await screen.findByText("TaskRiskAssessment")).toBeVisible();
  expect(screen.getByText("TASK-1")).toBeVisible();
});

it("renders trace sections without inventing graph edges", async () => {
  render(<TracePage />);
  await selectPersonnel("P-1");
  expect(await screen.findByText("任务与产出")).toBeVisible();
  expect(screen.queryByText("推测关系")).not.toBeInTheDocument();
});
```

- [ ] **Step 2: Verify system-feature tests fail**

Run: `cd frontend && npm test -- src/features/inference src/features/trace src/features/system`

Expected: FAIL because these pages are absent.

- [ ] **Step 3: Implement inference and semantic trace**

Inference rule choices come from `metadata.rules`; scope entity choices come from existing list APIs. Submit `ruleIds`, `scopeIds`, `asOf`, and `persist`. Render each result's rule ID, mapping key, subject ID, result Class, severity, evidence IDs, window, value, and persisted ID.

Trace uses the personnel trace response sections. `SemanticPath` displays only returned entity groupings and ontology-defined labels. Ontology page provides catalog tabs and validation form. Integrations page accepts JSON, validates syntax locally, posts unchanged payload to the Git or Jira endpoint, and renders backend outcomes.

- [ ] **Step 4: Verify system features**

Run: `cd frontend && npm test -- src/features/inference src/features/trace src/features/system && npm run typecheck`

Expected: selected tests PASS.

- [ ] **Step 5: Commit system features**

```bash
git add frontend/src/api/inference.ts frontend/src/api/integrations.ts frontend/src/features/inference frontend/src/features/trace frontend/src/features/system frontend/src/app/router.tsx
git commit -m "feat: add inference trace and integration tools"
```

## Task 9: Serve The SPA From FastAPI And Docker

**Files:**
- Modify: `tests/api/test_health.py`
- Modify: `app/main.py`
- Modify: `app/core/config.py`
- Modify: `Dockerfile`
- Modify: `.gitignore`

- [ ] **Step 1: Write a failing SPA fallback test**

```python
def test_spa_routes_serve_frontend_without_shadowing_api(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<h1>RDM Frontend</h1>", encoding="utf-8")
    client = TestClient(create_app(run_lifespan=False, frontend_dir=tmp_path))

    assert client.get("/").text == "<h1>RDM Frontend</h1>"
    assert client.get("/tasks/T-1").text == "<h1>RDM Frontend</h1>"
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/v1/ontology/metadata").status_code != 200
```

Use a registry-backed app for the final assertion so `/v1/ontology/metadata` remains the JSON API rather than SPA HTML.

- [ ] **Step 2: Verify the SPA test fails**

Run: `.venv/bin/python -m pytest tests/api/test_health.py::test_spa_routes_serve_frontend_without_shadowing_api -q`

Expected: FAIL because `frontend_dir` is not accepted.

- [ ] **Step 3: Implement static assets and SPA fallback**

Add `frontend_dir: Path | None` to settings and `create_app`. Mount `/assets` with `StaticFiles` only when the directory exists. Add explicit `GET /` and a final `GET /{frontend_path:path}` fallback that returns `index.html` and rejects prefixes reserved for API/docs/assets. Keep the fallback registration after all API routes.

Use a multi-stage Dockerfile:

```dockerfile
FROM node:22-slim AS frontend-builder
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend ./
RUN npm run build

FROM python:3.12-slim
ARG PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
ARG PIP_DEFAULT_TIMEOUT=100
ENV FRONTEND_DIR=/app/frontend-dist
WORKDIR /app
COPY pyproject.toml README.md ./
COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./alembic.ini
COPY ontology ./ontology
COPY scripts ./scripts
COPY --from=frontend-builder /frontend/dist /app/frontend-dist
RUN pip install --retries 5 . && mkdir -p /data/uploads && chmod +x /app/scripts/entrypoint.sh
EXPOSE 8000
ENTRYPOINT ["/app/scripts/entrypoint.sh"]
```

Add `frontend/node_modules/`, `frontend/dist/`, and `.superpowers/` to `.gitignore`.

- [ ] **Step 4: Verify SPA hosting and production build**

Run: `.venv/bin/python -m pytest tests/api/test_health.py -q`

Expected: API and SPA tests PASS.

Run: `cd frontend && npm run build`

Expected: production build exits 0.

Run: `docker compose up --build -d`

Expected: API, Neo4j, and MySQL become healthy and `curl --fail http://127.0.0.1:8000/` returns the SPA.

- [ ] **Step 5: Commit integrated delivery**

```bash
git add app/main.py app/core/config.py tests/api/test_health.py Dockerfile .gitignore frontend/package-lock.json
git commit -m "feat: serve frontend from FastAPI image"
```

## Task 10: Add End-To-End Acceptance And Documentation

**Files:**
- Create: `frontend/playwright.config.ts`
- Create: `frontend/e2e/manager-workflow.spec.ts`
- Create: `frontend/e2e/developer-workflow.spec.ts`
- Create: `frontend/e2e/responsive.spec.ts`
- Modify: `README.md`

- [ ] **Step 1: Write failing browser acceptance flows**

Manager flow creates unique personnel, project, and task IDs; links the task to the project and primary assignee; runs RDM-R001, RDM-R003, and RDM-R006; and asserts semantic evidence nodes appear.

Developer flow switches mode, chooses the created personnel, submits a work log, uploads a code artifact, and verifies workload and trace content.

Responsive flow uses 1440x900, 1024x768, and 390x844 viewports. It asserts no document horizontal overflow, no intersecting navigation/main bounding boxes, and visible access to workbench, tasks, work logs, artifacts, and more navigation.

- [ ] **Step 2: Verify browser flows fail before selectors exist**

Run: `cd frontend && TEST_BASE_URL=http://127.0.0.1:8000 npm run e2e`

Expected: FAIL on missing or incomplete workflow controls.

- [ ] **Step 3: Complete accessible names and document operation**

Use the exact command labels from the design: `新建任务`, `填报工时`, `上传产出`, `执行推理`, `保存更改`, `归档`, and `删除关系`. Add README commands for Vite development, production Compose, frontend tests, full tests, role switching, and service URLs.

- [ ] **Step 4: Run the complete verification gate**

Run: `cd frontend && npm test && npm run typecheck && npm run build`

Expected: all frontend tests PASS, TypeScript exits 0, and Vite build exits 0.

Run: `.venv/bin/ruff check . && .venv/bin/ruff format --check . && .venv/bin/mypy app`

Expected: all Python static checks PASS.

Run: `TEST_API_URL=http://127.0.0.1:8000 .venv/bin/python -m pytest -q`

Expected: the full Python suite and real-stack acceptance PASS.

Run: `cd frontend && TEST_BASE_URL=http://127.0.0.1:8000 npm run e2e`

Expected: manager, developer, and responsive Playwright flows PASS.

Run: `docker compose ps`

Expected: API, Neo4j, and MySQL are healthy.

- [ ] **Step 5: Perform visual browser verification**

Open `http://127.0.0.1:8000/` in the in-app browser. Inspect manager and developer workbenches at desktop and mobile widths. Confirm the semantic path rail renders, charts are nonblank, long IDs wrap or scroll, drawers remain within the viewport, buttons do not shift, and no text overlaps adjacent controls.

- [ ] **Step 6: Commit acceptance and docs**

```bash
git add frontend/e2e frontend/playwright.config.ts README.md
git commit -m "test: cover frontend lifecycle workflows"
```

## Completion Criteria

- The root URL serves the React application from the FastAPI image.
- Manager and developer role views are both usable without authentication entities.
- Every supported business write uses ontology/OpenAPI fields and proper idempotency.
- Relationship and rule selectors are driven by backend ontology metadata.
- Personnel, project, task, artifact, work-log, inference, analytics, trace, validation, and integration capabilities are reachable in the UI.
- No frontend code calculates SWRL outcomes, workload, completion, risk, or efficiency independently.
- Python, frontend unit, TypeScript, production build, Docker health, lifecycle acceptance, and browser tests all pass.
