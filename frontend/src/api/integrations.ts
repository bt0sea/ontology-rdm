import { apiRequest } from "./client";

export type IntegrationKind = "git" | "jira";

export function importIntegrationEvent(
  kind: IntegrationKind,
  payload: Record<string, unknown>,
): Promise<Record<string, unknown>> {
  return apiRequest(`/v1/integrations/${kind}/events`, {
    method: "POST",
    body: payload,
  });
}
