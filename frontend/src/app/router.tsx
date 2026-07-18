import { createBrowserRouter } from "react-router-dom";

import { AppShell } from "../components/layout/AppShell";
import { WorkbenchPage } from "../features/workbench/WorkbenchPage";
import { PersonnelPage } from "../features/personnel/PersonnelPage";
import { PersonnelDetailPage } from "../features/personnel/PersonnelDetailPage";
import { ProjectsPage } from "../features/projects/ProjectsPage";
import { ProjectDetailPage } from "../features/projects/ProjectDetailPage";
import { TasksPage } from "../features/tasks/TasksPage";
import { TaskDetailPage } from "../features/tasks/TaskDetailPage";
import { ArtifactsPage } from "../features/artifacts/ArtifactsPage";
import { WorkLogsPage } from "../features/worklogs/WorkLogsPage";
import { InferencePage } from "../features/inference/InferencePage";
import { TracePage } from "../features/trace/TracePage";
import { IntegrationsPage } from "../features/system/IntegrationsPage";
import { OntologyPage } from "../features/system/OntologyPage";

function PlaceholderPage({ title }: { title: string }) {
  return (
    <section className="page-placeholder">
      <p>ONTOLOGY WORKSPACE</p>
      <h1>{title}</h1>
    </section>
  );
}

export const router = createBrowserRouter([
  {
    element: <AppShell />,
    children: [
      { index: true, element: <WorkbenchPage /> },
      { path: "projects", element: <ProjectsPage /> },
      { path: "projects/:projectId", element: <ProjectDetailPage /> },
      { path: "tasks", element: <TasksPage /> },
      { path: "tasks/:taskId", element: <TaskDetailPage /> },
      { path: "personnel", element: <PersonnelPage /> },
      { path: "personnel/:personnelId", element: <PersonnelDetailPage /> },
      { path: "artifacts", element: <ArtifactsPage /> },
      { path: "work-logs", element: <WorkLogsPage /> },
      { path: "work-logs/new", element: <WorkLogsPage createInitially /> },
      { path: "inference", element: <InferencePage /> },
      { path: "trace", element: <TracePage /> },
      { path: "system", element: <OntologyPage /> },
      { path: "system/integrations", element: <IntegrationsPage /> },
    ],
  },
]);
