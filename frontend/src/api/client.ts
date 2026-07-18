import type { DomainErrorBody } from "./types";

export type ApiRequestOptions = Omit<RequestInit, "body"> & {
  body?: unknown;
};

export class ApiError extends Error {
  readonly status: number;
  readonly code?: string;
  readonly ontologyTerm?: string | null;
  readonly axiomOrRuleId?: string | null;
  readonly details?: unknown;

  constructor(status: number, body: DomainErrorBody) {
    super(body.message ?? `请求失败（HTTP ${status}）`);
    this.name = "ApiError";
    this.status = status;
    this.code = body.code;
    this.ontologyTerm = body.ontologyTerm;
    this.axiomOrRuleId = body.axiomOrRuleId;
    this.details = body.details;
  }
}

function isBusinessWrite(path: string, method: string): boolean {
  return (
    path.startsWith("/v1/") &&
    !path.startsWith("/v1/integrations/") &&
    ["POST", "PATCH", "DELETE"].includes(method)
  );
}

function isJsonBody(body: unknown): boolean {
  return (
    body !== undefined &&
    body !== null &&
    !(body instanceof FormData) &&
    !(body instanceof Blob) &&
    typeof body !== "string"
  );
}

function errorBody(value: unknown): DomainErrorBody {
  if (!value || typeof value !== "object") {
    return {};
  }
  const record = value as Record<string, unknown>;
  const candidate =
    record.detail && typeof record.detail === "object"
      ? (record.detail as Record<string, unknown>)
      : record;
  return {
    code: typeof candidate.code === "string" ? candidate.code : undefined,
    message: typeof candidate.message === "string" ? candidate.message : undefined,
    ontologyTerm:
      typeof candidate.ontologyTerm === "string" || candidate.ontologyTerm === null
        ? candidate.ontologyTerm
        : undefined,
    axiomOrRuleId:
      typeof candidate.axiomOrRuleId === "string" || candidate.axiomOrRuleId === null
        ? candidate.axiomOrRuleId
        : undefined,
    details: candidate.details,
  };
}

async function responsePayload(response: Response): Promise<unknown> {
  if (response.status === 204) {
    return undefined;
  }
  if (response.headers.get("Content-Type")?.includes("application/json")) {
    return response.json();
  }
  const text = await response.text();
  return text || undefined;
}

export async function apiRequest<T>(
  path: string,
  options: ApiRequestOptions = {},
): Promise<T> {
  const method = (options.method ?? "GET").toUpperCase();
  const headers = new Headers(options.headers);
  let body: BodyInit | undefined;

  if (isJsonBody(options.body)) {
    headers.set("Content-Type", "application/json");
    body = JSON.stringify(options.body);
  } else {
    body = options.body as BodyInit | undefined;
  }

  if (isBusinessWrite(path, method) && !headers.has("Idempotency-Key")) {
    headers.set("Idempotency-Key", `ui-${crypto.randomUUID()}`);
  }

  const response = await fetch(path, { ...options, method, headers, body });
  const payload = await responsePayload(response);
  if (!response.ok) {
    throw new ApiError(response.status, errorBody(payload));
  }
  return payload as T;
}
