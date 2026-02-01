"use client";

import { useEffect, useState } from "react";
import { Cpu, AlertCircle } from "lucide-react";
import type { JudgeModel, HealthResponse } from "@/lib/types";
import { fetchModels, fetchHealth } from "@/lib/api";

interface ModelSelectProps {
  selected: string | null;
  onSelect: (modelId: string) => void;
}

export default function ModelSelect({ selected, onSelect }: ModelSelectProps) {
  const [models, setModels] = useState<JudgeModel[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([fetchModels(), fetchHealth()])
      .then(([m, h]) => {
        setModels(m.models);
        setHealth(h);
      })
      .catch((err) => setError(err.message));
  }, []);

  const providerConfigured = (provider: string): boolean => {
    if (!health) return false;
    const key = provider.toLowerCase();
    return health.api_keys_configured[key] ?? false;
  };

  if (error) {
    return (
      <div className="alert alert-error">
        <AlertCircle size={16} />
        <span>Failed to load models: {error}</span>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-xl font-semibold">Select Judge Model</h2>
        <p className="text-sm text-base-content/60 mt-1">
          Choose which LLM will evaluate your Q&A pairs.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {models.map((model) => {
          const configured = providerConfigured(model.provider);
          return (
            <div
              key={model.id}
              className={`card bg-base-100 border transition-all ${
                !configured
                  ? "opacity-50 cursor-not-allowed"
                  : "cursor-pointer hover:shadow-md"
              } ${
                selected === model.id
                  ? "border-primary ring-2 ring-primary/20"
                  : "border-base-300"
              }`}
              onClick={() => configured && onSelect(model.id)}
            >
              <div className="card-body p-4 gap-2">
                <div className="flex items-center gap-2">
                  <Cpu size={16} className="text-primary" />
                  <span className="font-medium text-sm">{model.name}</span>
                </div>
                <span className="badge badge-sm badge-ghost">{model.provider}</span>
                <p className="text-xs text-base-content/50">{model.description}</p>
                <div className="text-xs text-base-content/40 mt-1">
                  <span>{(model.context_window / 1000).toFixed(0)}K context</span>
                  <span className="ml-2">
                    ${model.cost_per_1k_tokens.input}/1K in
                  </span>
                </div>
                {!configured && (
                  <span className="text-xs text-warning">API key not configured</span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
