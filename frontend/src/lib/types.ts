export interface Criterion {
  name: string;
  weight: number;
  hard_min: number;
  description: string;
}

export interface CriterionScore {
  score: number;
  reasoning: string;
  passed: boolean;
  issues: string[] | null;
}

export interface QAEvaluation {
  qa_id: number;
  question: string;
  answer: string;
  scores: Record<string, CriterionScore>;
  weighted_score: number;
  verdict: "PASS" | "REJECT";
  reason: string | null;
}

export interface EvaluationSummary {
  total: number;
  passed: number;
  failed: number;
  avg_score: number;
}

export interface SafetyWarning {
  type: string;
  severity: string;
  score: number;
  description: string;
  categories?: string[];
  attacks?: string[];
}

export interface QASafetyWarnings {
  qa_index: number;
  question: string;
  warnings: SafetyWarning[];
}

export interface EvaluationResponse {
  evaluations: QAEvaluation[];
  summary: EvaluationSummary;
  safety_warnings: QASafetyWarnings[];
}

export interface JudgeModel {
  id: string;
  name: string;
  provider: string;
  description: string;
  context_window: number;
  cost_per_1k_tokens: Record<string, number>;
}

export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
  api_keys_configured: Record<string, boolean>;
}

export interface Template {
  id: string;
  name: string;
  domain: string;
  description: string;
  criteria: Criterion[];
  created_at: string;
  updated_at: string;
}

export type Domain = "legal" | "medical" | "finance" | "general";

export type WizardStep =
  | "domain"
  | "upload"
  | "criteria"
  | "model"
  | "evaluating"
  | "results";
