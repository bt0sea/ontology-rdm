import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { TaskRelationshipDialog } from "./TaskRelationshipDialog";

const catalog = {
  namespace: "https://w3id.org/rdm/ontology#",
  topLevelClasses: ["DevelopmentTask", "ResearchPersonnel"],
  topLevelClassCount: 2,
  businessClassCount: 2,
  dataPropertyCount: 0,
  objectPropertyCount: 1,
  ruleCount: 0,
  enabledRuleCount: 0,
  classes: [
    {
      name: "DevelopmentTask",
      iri: "#DevelopmentTask",
      parents: [],
      topClass: "DevelopmentTask",
      label: "开发任务",
      unionMembers: [],
    },
  ],
  objectProperties: [
    {
      name: "primaryAssignedTo",
      iri: "#primaryAssignedTo",
      domain: "DevelopmentTask",
      range: "ResearchPersonnel",
      inverse: "primaryResponsibleFor",
      functional: true,
      irreflexive: false,
    },
  ],
  dataProperties: [],
  rules: [],
};

it("surfaces the single-primary-task axiom", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
      if ((init?.method ?? "GET") === "POST") {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              code: "ONTOLOGY_AXIOM_VIOLATION",
              message: "single primary task",
              ontologyTerm: "primaryAssignedTo",
              axiomOrRuleId: "AXIOM-SINGLE-ACTIVE-PRIMARY",
              details: {},
            }),
            {
              status: 409,
              headers: { "Content-Type": "application/json" },
            },
          ),
        );
      }
      return Promise.resolve(
        new Response(JSON.stringify(catalog), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      );
    }),
  );
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <TaskRelationshipDialog
        taskId="T-2"
        taskClass="DevelopmentTask"
        open
        onClose={vi.fn()}
      />
    </QueryClientProvider>,
  );

  await userEvent.selectOptions(
    await screen.findByLabelText("本体关系"),
    "primaryAssignedTo",
  );
  await userEvent.type(screen.getByLabelText("目标实体 ID"), "P-1");
  await userEvent.click(screen.getByRole("button", { name: "保存关系" }));

  expect(
    await screen.findByText("AXIOM-SINGLE-ACTIVE-PRIMARY"),
  ).toBeVisible();
});
