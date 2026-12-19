import type { paths } from "./schema";

// The status values come from the generated OpenAPI types, so a change to the API contract
// that is not reflected here fails the type-check.
type HealthResponse =
  paths["/api/health/"]["get"]["responses"]["200"]["content"]["application/json"];
export type HealthStatus = HealthResponse["status"];

function isHealthStatus(value: unknown): value is HealthStatus {
  return value === "ok" || value === "unavailable";
}

/** Asks the API whether it can reach the database. Resolves "unavailable" on a 503. */
export async function fetchHealth(signal?: AbortSignal): Promise<HealthStatus> {
  const response = await fetch("/api/health/", {
    headers: { Accept: "application/json" },
    signal,
  });
  if (response.status !== 200 && response.status !== 503) {
    throw new Error(`Unexpected response from the health check: ${response.status}`);
  }
  const body: unknown = await response.json();
  if (
    typeof body === "object" &&
    body !== null &&
    "status" in body &&
    isHealthStatus(body.status)
  ) {
    return body.status;
  }
  throw new Error("The health check returned an unexpected body.");
}
