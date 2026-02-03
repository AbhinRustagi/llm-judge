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
    if (step === "domain") return domain !== null;
    if (step === "upload") return file !== null;
    if (step === "criteria") {
      const sum = criteria.reduce((s, c) => s + c.weight, 0);
      return criteria.length > 0 && Math.abs(sum - 100) < 0.01;
    }
    if (step === "model") return selectedModel !== null;
    return false;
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
        file, criteria, selectedModel, threshold, domain, true,
      );
      setResults(response);
      setStep("results");
    } catch (err: unknown) {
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

  function renderStep() {
    if (step === "domain") {
      return <DomainSelect selected={domain} onSelect={handleDomainSelect} />;
    }
    if (step === "upload") {
      return <FileUploadStep file={file} onFileSelect={setFile} onClear={() => setFile(null)} />;
    }
    if (step === "criteria" && domain) {
      return (
        <CriteriaConfig
          domain={domain}
          criteria={criteria}
          onChange={setCriteria}
          threshold={threshold}
          onThresholdChange={setThreshold}
        />
      );
    }
    if (step === "model") {
      return <ModelSelect selected={selectedModel} onSelect={setSelectedModel} />;
    }
    if (step === "evaluating") {
      return <EvaluationProgress modelName={selectedModel || ""} />;
    }
    if (step === "results" && results) {
      return (
        <div className="space-y-6">
          <ResultsSummary summary={results.summary} />
          <SafetyWarnings warnings={results.safety_warnings} />
          <div className="space-y-3">
            {results.evaluations.map((ev) => (
              <QAEvaluationCard key={ev.qa_id} evaluation={ev} />
            ))}
          </div>
        </div>
      );
    }
    return null;
  }

  return (
    <main className="min-h-screen bg-base-200">
      <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
        <div className="text-center">
          <h1 className="text-3xl font-bold">LLM Judge</h1>
          <p className="text-sm text-base-content/50 mt-1">
            Evaluate Q&amp;A pairs using LLM judges
          </p>
          <p className="text-xs text-base-content/30 mt-0.5">
            Created by Abhin Rustagi
          </p>
        </div>

        <Stepper currentStep={step} />

        <div className="card bg-base-100 shadow-sm border border-base-300">
          <div className="card-body">
            {renderStep()}
            {error && (
              <div className="alert alert-error mt-4">
                <span>{error}</span>
              </div>
            )}
          </div>
        </div>

        {step !== "evaluating" && (
          <div className="flex justify-between">
            {step === "results" ? (
              <div className="flex justify-end w-full">
                <button className="btn btn-primary" onClick={reset}>
                  <RotateCcw size={16} /> New Evaluation
                </button>
              </div>
            ) : (
              <>
                <button className="btn btn-ghost" onClick={back} disabled={stepIndex <= 0}>
                  <ArrowLeft size={16} /> Back
                </button>
                <button className="btn btn-primary" onClick={next} disabled={!canAdvance()}>
                  {step === "model" ? (
                    <><Play size={16} /> Run Evaluation</>
                  ) : (
                    <>Next <ArrowRight size={16} /></>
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
