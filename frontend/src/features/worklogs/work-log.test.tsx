import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";

import { RoleProvider } from "../../app/role-context";
import { WorkLogDrawer } from "./WorkLogDrawer";

it("locks personnel to the active developer", async () => {
  localStorage.setItem(
    "rdm-role",
    JSON.stringify({ mode: "developer", personnelId: "P-1" }),
  );
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          items: [{ ontologyId: "P-1", name: "张工" }],
          total: 1,
          offset: 0,
          limit: 200,
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    ),
  );
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <RoleProvider>
        <WorkLogDrawer open onClose={vi.fn()} />
      </RoleProvider>
    </QueryClientProvider>,
  );

  expect(await screen.findByLabelText("研发人员")).toBeDisabled();
  expect(screen.getByLabelText("研发人员")).toHaveValue("P-1");
});
