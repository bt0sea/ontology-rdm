import { apiRequest } from "./client";
import type { InferenceRequest, InferenceResult } from "./types";

export function runInference(
  request: InferenceRequest,
): Promise<InferenceResult[]> {
  return apiRequest("/v1/inference/run", {
    method: "POST",
    body: request,
  });
}
