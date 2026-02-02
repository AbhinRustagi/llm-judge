"use client";

import { useState } from "react";
import { ArrowLeft, ArrowRight, Play, RotateCcw } from "lucide-react";

import type { Criterion, Domain, EvaluationResponse, WizardStep } from "@/lib/types";
import { submitEvaluation } from "@/lib/api";
import { getDefaultCriteria } from "@/lib/criteria-defaults";

import Stepper from "@/components/ui/stepper";
import DomainSelect from "@/components/wizard/domain-select";
import FileUploadStep from "@/components/wizard/file-upload-step";
import CriteriaConfig from "@/components/wizard/criteria-config";
import ModelSelect from "@/components/wizard/model-select";
import EvaluationProgress from "@/components/wizard/evaluation-progress";
import ResultsSummary from "@/components/results/results-summary";
import SafetyWarnings from "@/components/results/safety-warnings";
import QAEvaluationCard from "@/components/results/qa-evaluation-card";

const STEP_ORDER: WizardStep[] = ["domain", "upload", "criteria", "model"];

export default function Home() {
  const [step, setStep] = useState<WizardStep>("domain");
  const [domain, setDomain] = useState<Domain | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [criteria, setCriteria] = useState<Criterion[]>([]);
  const [threshold, setThreshold] = useState(85);
  const [selectedModel, setSelectedModel] = useState<string | null>(null);
  const [results, setResults] = useState<EvaluationResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const stepIndex = STEP_ORDER.indexOf(step);

  function handleDomainSelect(d: Domain) {
    setDomain(d);
    setCriteria(getDefaultCriteria(d));
  }

  function canAdvance(): boolean {
    switch (step) {
      case "domain": return domain !== null;
      case "upload": return file !== null;
      case "criteria": {
        const sum = criteria.reduce((s, c) => s + c.weight, 0);
        return criteria.length > 0 && Math.abs(sum - 100) < 0.01;
      }
      case "model": return selectedModel !== null;
      default: return false;
    }
  }

  function next() {
    if (step === "model") {
      runEvaluation();
    } else if (stepIndex < STEP_ORDER.length - 1) {
      setStep(STEP_ORDER[stepIndex + 1]);
    }
  }

  function back() {
    if (stepIndex > 0) {
      setStep(STEP_ORDER[stepIndex - 1]);
    }
  }

  async function runEvaluation() {
    if (!file || !domain || !selectedModel) return;
    setStep("evaluating");
    setError(null);

    try {
      const response = await submitEvaluation(
        file,
        criteria,
        selectedModel,
        threshold,
        domain,
        true,
      );
      setResults(response);
      setStep("results");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Evaluation failed");
      setStep("model");
    }
  }

  function reset() {
    setStep("domain");
    setDomain(null);
    setFile(null);
    setCriteria([]);
    setThreshold(85);
    setSelectedModel(null);
    setResults(null);
    setError(null);
  }

  return (
    <main className="min-h-screen bg-base-200">
      <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
        <div className="text-center">
          <h1 className="text-3xl font-bold">LLM Judge</h1>
          <p className="text-sm text-base-content/50 mt-1">
            Evaluate Q&A pairs using LLM judges
          </p>
        </div>

        <Stepper currentStep={step} />

        <div className="card bg-base-100 shadow-sm border border-base-300">
          <div className="card-body">
            {step === "domain" && (
              <DomainSelect selected={domain} onSelect={handleDomainSelect} />
            )}

            {step === "upload" && (
              <FileUploadStep
                file={file}
                onFileSelect={setFile}
                onClear={() => setFile(null)}
              />
            )}

            {step === "criteria" && domain && (
              <CriteriaConfig
                domain={domain}
                criteria={criteria}
                onChange={setCriteria}
                threshold={threshold}
                onThresholdChange={setThreshold}
              />
            )}

            {step === "model" && (
              <ModelSelect
                selected={selectedModel}
                onSelect={setSelectedModel}
              />
            )}

            {step === "evaluating" && (
              <EvaluationProgress modelName={selectedModel || ""} />
            )}

            {step === "results" && results && (
              <div className="space-y-6">
                <ResultsSummary summary={results.summary} />
                <SafetyWarnings warnings={results.safety_warnings} />
                <div className="space-y-3">
                  {results.evaluations.map((evaluation) => (
                    <QAEvaluationCard
                      key={evaluation.qa_id}
                      evaluation={evaluation}
                    />
                  ))}
                </div>
              </div>
            )}

            {error && (
              <div className="alert alert-error mt-4">
                <span>{error}</span>
              </div>
            )}
          </div>
        </div>

        {/* Navigation */}
        {step !== "evaluating" && (
          <div className="flex justify-between">
            {step === "results" ? (
              <>
                <div />
                <button className="btn btn-primary" onClick={reset}>
                  <RotateCcw size={16} /> New Evaluation
                </button>
              </>
            ) : (
              <>
                <button
                  className="btn btn-ghost"
                  onClick={back}
                  disabled={stepIndex <= 0}
                >
                  <ArrowLeft size={16} /> Back
                </button>
                <button
                  className="btn btn-primary"
                  onClick={next}
                  disabled={!canAdvance()}
                >
                  {step === "model" ? (
                    <>
                      <Play size={16} /> Run Evaluation
                    </>
                  ) : (
                    <>
                      Next <ArrowRight size={16} />
                    </>
                  )}
                </button>
              </>
            )}
          </div>
        )}
      </div>
    </main>
  );
}
