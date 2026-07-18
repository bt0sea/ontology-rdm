import type { OntologyCatalog } from "../api/types";
import { classesUnder, relationshipsFor } from "./catalog";

function makeCatalog(
  overrides: Partial<OntologyCatalog> = {},
): OntologyCatalog {
  return {
    namespace: "https://w3id.org/rdm/ontology#",
    topLevelClasses: ["DevelopmentTask"],
    topLevelClassCount: 1,
    businessClassCount: 2,
    dataPropertyCount: 0,
    objectPropertyCount: 0,
    ruleCount: 0,
    enabledRuleCount: 0,
    classes: [
      {
        name: "DevelopmentTask",
        iri: "#DevelopmentTask",
        parents: ["OntologyEntity"],
        topClass: "DevelopmentTask",
        label: "开发任务",
        unionMembers: [],
      },
      {
        name: "CodingTask",
        iri: "#CodingTask",
        parents: ["DevelopmentTask"],
        topClass: "DevelopmentTask",
        label: "编码任务",
        unionMembers: [],
      },
      {
        name: "ProjectItem",
        iri: "#ProjectItem",
        parents: [],
        topClass: null,
        label: "项目组成项",
        unionMembers: ["DevelopmentTask", "DevelopmentArtifact"],
      },
    ],
    objectProperties: [],
    dataProperties: [],
    rules: [],
    ...overrides,
  };
}

it("returns only relationships compatible with a task subject", () => {
  const catalog = makeCatalog({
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
      {
        name: "createdBy",
        iri: "#createdBy",
        domain: "DevelopmentArtifact",
        range: "ResearchPersonnel",
        inverse: "createdArtifact",
        functional: false,
        irreflexive: false,
      },
    ],
  });

  expect(relationshipsFor(catalog, "CodingTask").map((item) => item.name)).toEqual([
    "primaryAssignedTo",
  ]);
});

it("resolves OWL union classes without a relationship fallback list", () => {
  const catalog = makeCatalog({
    objectProperties: [
      {
        name: "belongsToProject",
        iri: "#belongsToProject",
        domain: "ProjectItem",
        range: "Project",
        inverse: "hasProjectItem",
        functional: true,
        irreflexive: false,
      },
    ],
  });

  expect(relationshipsFor(catalog, "CodingTask").map((item) => item.name)).toEqual([
    "belongsToProject",
  ]);
  expect(classesUnder(catalog, "DevelopmentTask").map((item) => item.name)).toEqual([
    "CodingTask",
    "DevelopmentTask",
  ]);
});
