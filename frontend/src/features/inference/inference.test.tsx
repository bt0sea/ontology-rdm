import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { InferencePage } from "./InferencePage";

it("submits selected ontology rule ids and renders evidence", async () => {
  const metadata = {
    namespace: "#",
    topLevelClasses: [],
    topLevelClassCount: 7,
    businessClassCount: 1,
    dataPropertyCount: 0,
    objectPropertyCount: 0,
    ruleCount: 1,
    enabledRuleCount: 1,
    classes: [],
    objectProperties: [],
    dataProperties: [],
    rules: [
      {
        ruleId: "RDM-R003",
        iri: "#RDM-R003",
        mappingKey: "overdue_task",
        enabled: true,
        severity: "High",
        threshold: 0,
        secondaryThreshold: null,
        tertiaryThreshold: null,
        windowDays: 1,
      },
    ],
  };
  vi.stubGlobal(
    "fetch",
    vi.fn((_input: RequestInfo | URL, init?: RequestInit) =>
      Promise.resolve(
        new Response(
          JSON.stringify(
            init?.method === "POST"
              ? [
                  {
                    ruleId: "RDM-R003",
                    mappingKey: "overdue_task",
                    subjectId: "TASK-1",
                    resultClass: "TaskRiskAssessment",
                    severity: "High",
                    evidenceIds: ["TASK-1"],
                    value: 3,
                  },
                ]
              : metadata,
          ),
          { status: 200, headers: { "Content-Type": "application/json" } },
        ),
      ),
    ),
  );
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(<QueryClientProvider client={queryClient}><InferencePage /></QueryClientProvider>);

  await userEvent.click(await screen.findByLabelText("RDM-R003"));
  await userEvent.click(screen.getByRole("button", { name: "执行推理" }));

  expect(await screen.findByText("TaskRiskAssessment")).toBeVisible();
  expect(screen.getAllByText("TASK-1").length).toBeGreaterThan(0);
});
