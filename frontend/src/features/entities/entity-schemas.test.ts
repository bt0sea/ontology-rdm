import { toEntityPatch } from "./entity-schemas";

it("keeps ontology identity immutable in patch payloads", () => {
  expect(
    toEntityPatch({
      ontologyId: "T-1",
      ontologyClass: "CodingTask",
      name: "Changed",
    }),
  ).toEqual({ properties: { name: "Changed" } });
});

it("omits unchanged and server-managed values", () => {
  expect(
    toEntityPatch(
      {
        ontologyId: "P-1",
        ontologyClass: "Developer",
        name: "张工",
        description: "平台",
        createdAt: "2026-07-17T00:00:00Z",
      },
      { name: "张工", description: "后端" },
    ),
  ).toEqual({ properties: { description: "平台" } });
});
