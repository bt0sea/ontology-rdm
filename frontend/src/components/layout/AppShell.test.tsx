import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";

import { RoleProvider } from "../../app/role-context";
import { AppShell } from "./AppShell";

it("exposes the dual-role context and ontology work navigation", () => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });

  render(
    <QueryClientProvider client={queryClient}>
      <RoleProvider>
        <MemoryRouter>
          <Routes>
            <Route element={<AppShell />}>
              <Route index element={<h1>研发运行中心</h1>} />
            </Route>
          </Routes>
        </MemoryRouter>
      </RoleProvider>
    </QueryClientProvider>,
  );

  expect(screen.getByRole("banner")).toBeVisible();
  expect(screen.getByRole("button", { name: "管理者" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  expect(screen.getAllByRole("link", { name: "任务" }).length).toBeGreaterThan(0);
  expect(screen.getByRole("link", { name: "本体与集成" })).toHaveAttribute(
    "href",
    "/system",
  );
});
