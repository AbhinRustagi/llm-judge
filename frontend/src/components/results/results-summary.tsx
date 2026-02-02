"use client";

import { CheckCircle, XCircle, BarChart3, Hash } from "lucide-react";
import type { EvaluationSummary } from "@/lib/types";

interface ResultsSummaryProps {
  summary: EvaluationSummary;
}

export default function ResultsSummary({ summary }: ResultsSummaryProps) {
  const passRate = summary.total > 0
    ? ((summary.passed / summary.total) * 100).toFixed(0)
    : "0";

  const cards = [
    { label: "Total Pairs", value: summary.total, icon: Hash, color: "" },
    { label: "Passed", value: summary.passed, icon: CheckCircle, color: "text-success" },
    { label: "Failed", value: summary.failed, icon: XCircle, color: "text-error" },
    { label: "Avg Score", value: summary.avg_score.toFixed(1), icon: BarChart3, color: "" },
  ];

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Results</h2>
        <span className="badge badge-lg">{passRate}% pass rate</span>
      </div>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {cards.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="card bg-base-100 border border-base-300">
            <div className="card-body p-4 gap-1">
              <div className="flex items-center gap-2">
                <Icon size={16} className={color || "text-base-content/50"} />
                <span className="text-xs text-base-content/50">{label}</span>
              </div>
              <span className={`text-2xl font-bold ${color}`}>{value}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
