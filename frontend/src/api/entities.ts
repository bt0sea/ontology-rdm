import { apiRequest } from "./client";
import type { OntologyEntity, PageResponse } from "./types";

export type EntityResource =
  | "personnel"
  | "projects"
  | "tasks"
  | "artifacts"
  | "work-logs";

export function listEntities<T extends OntologyEntity = OntologyEntity>(
  resource: EntityResource,
  offset = 0,
  limit = 50,
): Promise<PageResponse<T>> {
  return apiRequest<PageResponse<T>>(
    `/v1/${resource}?offset=${offset}&limit=${limit}`,
  );
}

export function getEntity<T extends OntologyEntity = OntologyEntity>(
  resource: EntityResource,
  ontologyId: string,
): Promise<T> {
  return apiRequest<T>(
    `/v1/${resource}/${encodeURIComponent(ontologyId)}`,
  );
}

export function createEntity<T extends OntologyEntity = OntologyEntity>(
  resource: EntityResource,
  entity: Record<string, unknown>,
): Promise<T> {
  return apiRequest<T>(`/v1/${resource}`, {
    method: "POST",
    body: entity,
  });
}

export function patchEntity<T extends OntologyEntity = OntologyEntity>(
  resource: EntityResource,
  ontologyId: string,
  properties: Record<string, unknown>,
): Promise<T> {
  return apiRequest<T>(
    `/v1/${resource}/${encodeURIComponent(ontologyId)}`,
    { method: "PATCH", body: { properties } },
  );
}

export function archiveEntity(
  resource: EntityResource,
  ontologyId: string,
): Promise<void> {
  return apiRequest<void>(
    `/v1/${resource}/${encodeURIComponent(ontologyId)}`,
    { method: "DELETE" },
  );
}
