import { apiRequest } from "./client";
import type { OntologyCatalog } from "./types";

export function getOntologyCatalog(): Promise<OntologyCatalog> {
  return apiRequest<OntologyCatalog>("/v1/ontology/metadata");
}

export interface OntologyValidationResult {
  valid: boolean;
  resolvedClass: string;
  resolvedRelationships: string[];
  violations: Array<Record<string, unknown>>;
}

export function validateOntologyPayload(input: {
  ontologyClass: string;
  properties: Record<string, unknown>;
  relationships: string[];
}): Promise<OntologyValidationResult> {
  return apiRequest("/v1/ontology/validate", { method: "POST", body: input });
}
