import { apiRequest } from "./client";
import type { OntologyEntity } from "./types";

interface ArtifactUploadInput {
  metadata: Record<string, unknown>;
  file: File;
  personId: string;
  taskId: string;
  projectId: string;
}

export function buildArtifactFormData(input: ArtifactUploadInput): FormData {
  const form = new FormData();
  form.set("metadata", JSON.stringify(input.metadata));
  form.set("file", input.file);
  form.set("personId", input.personId);
  form.set("taskId", input.taskId);
  form.set("projectId", input.projectId);
  return form;
}

export function uploadArtifact(
  input: ArtifactUploadInput,
): Promise<OntologyEntity> {
  return apiRequest("/v1/artifacts/upload", {
    method: "POST",
    body: buildArtifactFormData(input),
  });
}

export interface WorkLogSubmission {
  workLog: Record<string, unknown>;
  personId: string;
  taskId: string;
  projectId: string;
}

export function submitWorkLog(
  input: WorkLogSubmission,
): Promise<OntologyEntity> {
  return apiRequest("/v1/work-logs", { method: "POST", body: input });
}
