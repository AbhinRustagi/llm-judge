"use client";

import { CheckCircle, XCircle, ChevronDown } from "lucide-react";
import type { QAEvaluation } from "@/lib/types";

interface QAEvaluationCardProps {
  evaluation: QAEvaluation;
}

export default function QAEvaluationCard({ evaluation }: QAEvaluationCardProps) {
  const passed = evaluation.verdict === "PASS";

  return (
    <div className="collapse collapse-arrow bg-base-100 border border-base-300 rounded-lg">
      <input type="checkbox" />
      <div className="collapse-title">
        <div className="flex items-center gap-3">
          {passed ? (
            <CheckCircle size={18} className="text-success shrink-0" />
          ) : (
            <XCircle size={18} className="text-error shrink-0" />
          )}
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2">
              <span className="font-medium text-sm">Q&A #{evaluation.qa_id}</span>
              <span
                className={`badge badge-sm ${passed ? "badge-success" : "badge-error"}`}
              >
                {evaluation.verdict}
              </span>
              <span className="text-sm text-base-content/50">
                {evaluation.weighted_score.toFixed(1)}
              </span>
            </div>
            <p className="text-xs text-base-content/50 truncate mt-0.5">
              {evaluation.question}
            </p>
          </div>
        </div>
      </div>
      <div className="collapse-content">
        <div className="space-y-4 pt-2">
          {evaluation.reason && (
            <div className="text-sm text-error bg-error/5 p-2 rounded">
              {evaluation.reason}
            </div>
          )}

          <div>
            <h4 className="text-xs font-semibold uppercase text-base-content/40 mb-1">
              Question
            </h4>
            <p className="text-sm">{evaluation.question}</p>
          </div>

          <div>
            <h4 className="text-xs font-semibold uppercase text-base-content/40 mb-1">
              Answer
            </h4>
            <p className="text-sm whitespace-pre-wrap">{evaluation.answer}</p>
          </div>

          <div>
            <h4 className="text-xs font-semibold uppercase text-base-content/40 mb-2">
              Criterion Scores
            </h4>
            <div className="space-y-3">
              {Object.entries(evaluation.scores).map(([name, score]) => (
                <div key={name} className="space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium">{name}</span>
                    <div className="flex items-center gap-2">
                      <span
                        className={`text-sm font-mono ${
                          score.passed ? "text-success" : "text-error"
                        }`}
                      >
                        {score.score.toFixed(0)}
                      </span>
                      {score.passed ? (
                        <CheckCircle size={14} className="text-success" />
                      ) : (
                        <XCircle size={14} className="text-error" />
                      )}
                    </div>
                  </div>
                  <progress
                    className={`progress w-full ${
                      score.passed ? "progress-success" : "progress-error"
                    }`}
                    value={score.score}
                    max={100}
                  />
                  <p className="text-xs text-base-content/50">{score.reasoning}</p>
                  {score.issues && score.issues.length > 0 && (
                    <ul className="text-xs text-error/70 list-disc list-inside">
                      {score.issues.map((issue, i) => (
                        <li key={i}>{issue}</li>
                      ))}
                    </ul>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
