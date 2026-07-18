import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { TracePage } from "./TracePage";

it("renders trace sections without inventing graph edges", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn((input: RequestInfo | URL) => {
      const body = String(input).includes("/trace")
        ? {
            personnelId: "P-1",
            projects: [{ ontologyId: "PRJ-1", name: "RDM" }],
            tasks: [{ ontologyId: "TASK-1", name: "本体任务" }],
            artifacts: [{ ontologyId: "ART-1", name: "提交" }],
            defects: [],
            reviews: [],
            workLogs: [],
          }
        : {
            items: [{ ontologyId: "P-1", name: "张工" }],
            total: 1,
            offset: 0,
            limit: 200,
          };
      return Promise.resolve(
        new Response(JSON.stringify(body), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      );
    }),
  );
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(<QueryClientProvider client={queryClient}><TracePage /></QueryClientProvider>);

  await screen.findByRole("option", { name: "张工 · P-1" });
  await userEvent.selectOptions(screen.getByLabelText("研发人员"), "P-1");

  expect(await screen.findByText("任务与产出")).toBeVisible();
  expect(screen.queryByText("推测关系")).not.toBeInTheDocument();
});
