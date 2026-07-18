import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";

import { IntegrationsPage } from "./IntegrationsPage";

it("validates JSON locally and forwards a Git event unchanged", async () => {
  const fetchMock = vi.fn().mockResolvedValue(
    new Response(JSON.stringify({ outcome: "created", ontologyId: "COMMIT-1" }), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    }),
  );
  vi.stubGlobal("fetch", fetchMock);
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter><IntegrationsPage /></MemoryRouter>
    </QueryClientProvider>,
  );

  fireEvent.change(screen.getByLabelText("事件 JSON"), {
    target: { value: "{bad" },
  });
  await userEvent.click(screen.getByRole("button", { name: "导入 Git 事件" }));
  expect(screen.getByText("JSON 语法无效")).toBeVisible();
  expect(fetchMock).not.toHaveBeenCalled();

  fireEvent.change(screen.getByLabelText("事件 JSON"), {
    target: { value: '{"event_id":"evt-1","event_type":"push"}' },
  });
  await userEvent.click(screen.getByRole("button", { name: "导入 Git 事件" }));
  expect(
    await screen.findByText(
      (content, element) =>
        element?.tagName === "PRE" && content.includes("COMMIT-1"),
    ),
  ).toBeVisible();
  expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body))).toEqual({
    event_id: "evt-1",
    event_type: "push",
  });
});
