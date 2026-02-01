"use client";

import { Scale, Heart, TrendingUp, BookOpen } from "lucide-react";
import type { Domain } from "@/lib/types";

const DOMAINS: { id: Domain; label: string; description: string; icon: typeof Scale }[] = [
  { id: "legal", label: "Legal", description: "Citation accuracy, jurisdiction, fabrication detection", icon: Scale },
  { id: "medical", label: "Medical", description: "Medical accuracy, patient safety, evidence-based claims", icon: Heart },
  { id: "finance", label: "Finance", description: "Data accuracy, regulatory compliance, risk disclosure", icon: TrendingUp },
  { id: "general", label: "General", description: "Factual accuracy, clarity, completeness", icon: BookOpen },
];

interface DomainSelectProps {
  selected: Domain | null;
  onSelect: (domain: Domain) => void;
}

export default function DomainSelect({ selected, onSelect }: DomainSelectProps) {
  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-xl font-semibold">Select Domain</h2>
        <p className="text-sm text-base-content/60 mt-1">
          Choose the domain context for evaluation. This adjusts scoring criteria
          and prompt guidance.
        </p>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {DOMAINS.map(({ id, label, description, icon: Icon }) => (
          <div
            key={id}
            className={`card bg-base-100 border cursor-pointer transition-all hover:shadow-md ${
              selected === id
                ? "border-primary ring-2 ring-primary/20"
                : "border-base-300"
            }`}
            onClick={() => onSelect(id)}
          >
            <div className="card-body p-4">
              <div className="flex items-center gap-3">
                <div className={`p-2 rounded-lg ${selected === id ? "bg-primary/10 text-primary" : "bg-base-200"}`}>
                  <Icon size={20} />
                </div>
                <div>
                  <h3 className="font-medium">{label}</h3>
                  <p className="text-xs text-base-content/50">{description}</p>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
