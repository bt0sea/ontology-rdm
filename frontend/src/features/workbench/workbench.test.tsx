import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import type { RoleState } from "../../app/role-context";
import { RoleProvider } from "../../app/role-context";
import { WorkbenchPage } from "./WorkbenchPage";

function jsonResponse(body: unknown) {
  return new Response(JSON.stringify(body), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
}

function responseFor(input: RequestInfo | URL) {
  const url = String(input);
  if (url.includes("/workload")) {
    return jsonResponse({
      personnelId: "P-1",
      loggedHours: 32,
      activeTaskCount: 2,
      activePrimaryTaskCount: 1,
      overloaded: false,
    });
  }
  if (url.includes("/efficiency")) {
    return jsonResponse({
      personnelId: "P-1",
      codeLines: 820,
      fixedDefects: 4,
      deliveredTasks: 3,
      averageCoverage: 86,
      onTimeRate: 92,
    });
  }
  if (url.includes("/trace")) {
    return jsonResponse({
      personnelId: "P-1",
      projects: [],
      tasks: [{ ontologyId: "T-1", name: "本体目录", taskStatus: "InProgress" }],
      artifacts: [],
      defects: [],
      reviews: [],
      workLogs: [],
    });
  }
  if (url.includes("/analytics/projects/")) {
    return jsonResponse({
      projectId: "PRJ-1",
      taskCount: 4,
      completedTaskCount: 2,
      completionPercentage: 50,
    });
  }
  if (url.includes("/analytics/tasks/risks")) {
    return jsonResponse([{ ontologyId: "RISK-1", subjectId: "T-1" }]);
  }
  if (url.includes("/inference/warnings")) {
    return jsonResponse([{ ontologyId: "WARN-1", subjectId: "P-1" }]);
  }
  if (url.includes("/projects")) {
    return jsonResponse({
      items: [{ ontologyId: "PRJ-1", name: "RDM", projectStatus: "Active" }],
      total: 1,
      offset: 0,
      limit: 8,
    });
  }
  return jsonResponse({
    items: [{ ontologyId: "P-1", name: "张工" }],
    total: 1,
    offset: 0,
    limit: 200,
  });
}

function renderWorkbench(role: RoleState) {
  localStorage.setItem("rdm-role", JSON.stringify(role));
  vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => Promise.resolve(responseFor(input))));
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <RoleProvider>
        <MemoryRouter>
          <WorkbenchPage />
        </MemoryRouter>
      </RoleProvider>
    </QueryClientProvider>,
  );
}

it("shows organization risk and project focus for managers", async () => {
  renderWorkbench({ mode: "manager", personnelId: null });

  expect(await screen.findByRole("heading", { name: "研发运行中心" })).toBeVisible();
  expect(screen.getByText("需要处理")).toBeVisible();
  expect(screen.getByText("团队负荷与交付")).toBeVisible();
});

it("shows personal tasks and work-log action for developers", async () => {
  renderWorkbench({ mode: "developer", personnelId: "P-1" });

  expect(await screen.findByText("我的任务")).toBeVisible();
  expect(screen.getByRole("link", { name: "填报工时" })).toHaveAttribute(
    "href",
    "/work-logs/new",
  );
});
