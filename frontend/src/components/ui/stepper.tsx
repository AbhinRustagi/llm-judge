"use client";

import { Check } from "lucide-react";
import type { WizardStep } from "@/lib/types";

const STEPS: { key: WizardStep; label: string }[] = [
  { key: "domain", label: "Domain" },
  { key: "upload", label: "Upload" },
  { key: "criteria", label: "Criteria" },
  { key: "model", label: "Model" },
  { key: "results", label: "Results" },
];

interface StepperProps {
  currentStep: WizardStep;
}

export default function Stepper({ currentStep }: StepperProps) {
  const currentIndex = STEPS.findIndex((s) => s.key === currentStep);
  const activeIndex =
    currentStep === "evaluating" || currentStep === "results" ? 4 : currentIndex;

  return (
    <ul className="steps steps-horizontal w-full">
      {STEPS.map((step, i) => (
        <li
          key={step.key}
          className={`step ${i <= activeIndex ? "step-primary" : ""}`}
        >
          {i < activeIndex ? (
            <span className="inline-flex items-center gap-1">
              <Check size={14} /> {step.label}
            </span>
          ) : (
            step.label
          )}
        </li>
      ))}
    </ul>
  );
}
