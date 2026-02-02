"use client";

import { AlertTriangle, ChevronDown } from "lucide-react";
import type { QASafetyWarnings } from "@/lib/types";

interface SafetyWarningsProps {
  warnings: QASafetyWarnings[];
}

export default function SafetyWarnings({ warnings }: SafetyWarningsProps) {
  if (warnings.length === 0) return null;

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-2 text-warning">
        <AlertTriangle size={18} />
        <h3 className="font-semibold">
          Safety Warnings ({warnings.length} pair{warnings.length !== 1 ? "s" : ""})
        </h3>
      </div>
      {warnings.map((w) => (
        <div key={w.qa_index} className="collapse collapse-arrow bg-warning/5 border border-warning/20 rounded-lg">
          <input type="checkbox" />
          <div className="collapse-title flex items-center gap-2 text-sm font-medium">
            <span>Q&A #{w.qa_index + 1}</span>
            <span className="text-base-content/50 font-normal truncate">
              {w.question}
            </span>
          </div>
          <div className="collapse-content">
            <div className="space-y-2 pt-2">
              {w.warnings.map((warning, i) => (
                <div key={i} className="flex items-start gap-2 text-sm">
                  <span
                    className={`badge badge-sm ${
                      warning.severity === "high"
                        ? "badge-error"
                        : "badge-warning"
                    }`}
                  >
                    {warning.severity}
                  </span>
                  <div>
                    <span className="font-medium capitalize">{warning.type}</span>
                    <span className="text-base-content/60 ml-1">
                      — {warning.description}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
