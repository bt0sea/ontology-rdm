import { apiRequest } from "./client";

export interface RelationshipCommand {
  subjectId: string;
  relationship: string;
  objectId: string;
}

export function createTaskRelationship(
  taskId: string,
  command: RelationshipCommand,
): Promise<Record<string, unknown>> {
  return apiRequest(
    `/v1/tasks/${encodeURIComponent(taskId)}/relationships`,
    { method: "POST", body: command },
  );
}

export function deleteTaskRelationship(
  taskId: string,
  command: RelationshipCommand,
): Promise<Record<string, unknown>> {
  return apiRequest(
    `/v1/tasks/${encodeURIComponent(taskId)}/relationships`,
    { method: "DELETE", body: command },
  );
}
