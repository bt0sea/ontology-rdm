import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { RoleProvider, useRole } from "./role-context";
import { RoleSwitcher } from "../components/layout/RoleSwitcher";

function RoleProbe() {
  const { role } = useRole();
  return (
    <output data-testid="role-state">
      {role.mode}:{role.personnelId ?? "none"}
    </output>
  );
}

function renderSwitcher() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <RoleProvider>
        <RoleSwitcher />
        <RoleProbe />
      </RoleProvider>
    </QueryClientProvider>,
  );
}

describe("role context", () => {
  it("requires a personnel selection in developer mode", async () => {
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
    renderSwitcher();

    await userEvent.click(screen.getByRole("button", { name: "研发人员" }));

    expect(await screen.findByLabelText("当前研发人员")).toBeVisible();
    expect(screen.getByText("请选择人员以进入个人工作台")).toBeVisible();
  });

  it("restores the selected role and personnel", () => {
    localStorage.setItem(
      "rdm-role",
      JSON.stringify({ mode: "developer", personnelId: "P-1" }),
    );

    render(
      <RoleProvider>
        <RoleProbe />
      </RoleProvider>,
    );

    expect(screen.getByTestId("role-state")).toHaveTextContent("developer:P-1");
  });
});
