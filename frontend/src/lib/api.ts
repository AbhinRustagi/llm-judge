import type {
  Criterion,
  EvaluationResponse,
  HealthResponse,
  JudgeModel,
  Template,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "";

class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({
      detail: response.statusText,
    }));
    throw new ApiError(response.status, body.detail || body.message || "Request failed");
  }
  return response.json();
}

export function fetchHealth(): Promise<HealthResponse> {
  return request("/api/health");
}

export function fetchModels(): Promise<{ models: JudgeModel[] }> {
  return request("/api/models");
}

export function submitEvaluation(
  file: File,
  criteria: Criterion[],
  judgeModel: string,
  globalThreshold: number,
  domain: string,
  enableSafetyChecks: boolean,
): Promise<EvaluationResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("criteria", JSON.stringify(criteria));
  formData.append("judge_model", judgeModel);
  formData.append("global_threshold", String(globalThreshold));
  formData.append("domain", domain);
  formData.append("enable_safety_checks", String(enableSafetyChecks));

  return request("/api/evaluate", { method: "POST", body: formData });
}

export function fetchTemplates(
  domain?: string,
): Promise<{ templates: Template[] }> {
  const params = domain ? `?domain=${domain}` : "";
  return request(`/api/templates${params}`);
}

export function createTemplate(
  name: string,
  domain: string,
  description: string,
  criteria: Criterion[],
): Promise<Template> {
  return request("/api/templates", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, domain, description, criteria }),
  });
}

export function deleteTemplate(templateId: string): Promise<void> {
  return request(`/api/templates/${templateId}`, { method: "DELETE" });
}

export { ApiError };
