"use client";

import { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";

const PHASES = [
  "Parsing file...",
  "Extracting Q&A pairs...",
  "Running safety checks...",
  "Evaluating with LLM judge...",
  "Computing scores...",
];

interface EvaluationProgressProps {
  modelName: string;
}

export default function EvaluationProgress({ modelName }: EvaluationProgressProps) {
  const [phase, setPhase] = useState(0);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setProgress((p) => {
        if (p >= 95) return 95;
        const increment = Math.random() * 8 + 2;
        return Math.min(95, p + increment);
      });
    }, 800);

    const phaseInterval = setInterval(() => {
      setPhase((p) => Math.min(p + 1, PHASES.length - 1));
    }, 3000);

    return () => {
      clearInterval(interval);
      clearInterval(phaseInterval);
    };
  }, []);

  return (
    <div className="flex flex-col items-center justify-center py-12 space-y-6">
      <Loader2 size={40} className="animate-spin text-primary" />
      <div className="text-center space-y-2">
        <h2 className="text-xl font-semibold">Evaluating...</h2>
        <p className="text-sm text-base-content/60">{PHASES[phase]}</p>
        <p className="text-xs text-base-content/40">Using {modelName}</p>
      </div>
      <div className="w-full max-w-sm">
        <progress
          className="progress progress-primary w-full"
          value={progress}
          max={100}
        />
      </div>
    </div>
  );
}
