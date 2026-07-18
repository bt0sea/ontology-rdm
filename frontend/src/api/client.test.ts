import { apiRequest } from "./client";

describe("apiRequest", () => {
  it("adds an idempotency key to business writes", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("{}", { status: 201 })));

    await apiRequest("/v1/tasks", {
      method: "POST",
      body: { ontologyClass: "CodingTask" },
    });

    const [, init] = vi.mocked(fetch).mock.calls[0];
    expect(new Headers(init?.headers).get("Idempotency-Key")).toMatch(/^ui-/);
  });

  it("preserves ontology error details", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            code: "ONTOLOGY_AXIOM_VIOLATION",
            message: "single primary task",
            ontologyTerm: "primaryAssignedTo",
            axiomOrRuleId: "AXIOM-SINGLE-ACTIVE-PRIMARY",
            details: {},
          }),
          { status: 409, headers: { "Content-Type": "application/json" } },
        ),
      ),
    );

    await expect(
      apiRequest("/v1/tasks/T-1/relationships", { method: "POST", body: {} }),
    ).rejects.toMatchObject({
      axiomOrRuleId: "AXIOM-SINGLE-ACTIVE-PRIMARY",
      status: 409,
    });
  });
});
