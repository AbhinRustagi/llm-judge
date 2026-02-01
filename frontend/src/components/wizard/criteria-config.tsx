"use client";

import { useEffect, useState } from "react";
import { Plus, Trash2, Download, Save } from "lucide-react";
import type { Criterion, Domain, Template } from "@/lib/types";
import { getDefaultCriteria } from "@/lib/criteria-defaults";
import { fetchTemplates, createTemplate } from "@/lib/api";

interface CriteriaConfigProps {
  domain: Domain;
  criteria: Criterion[];
  onChange: (criteria: Criterion[]) => void;
  threshold: number;
  onThresholdChange: (value: number) => void;
}

export default function CriteriaConfig({
  domain,
  criteria,
  onChange,
  threshold,
  onThresholdChange,
}: CriteriaConfigProps) {
  const [templates, setTemplates] = useState<Template[]>([]);
  const [saving, setSaving] = useState(false);
  const [templateName, setTemplateName] = useState("");

  useEffect(() => {
    fetchTemplates(domain)
      .then((r) => setTemplates(r.templates))
      .catch(() => {});
  }, [domain]);

  const weightSum = criteria.reduce((s, c) => s + c.weight, 0);
  const weightsValid = Math.abs(weightSum - 100) < 0.01;

  function addCriterion() {
    onChange([
      ...criteria,
      { name: "", weight: 0, hard_min: 0, description: "" },
    ]);
  }

  function removeCriterion(index: number) {
    onChange(criteria.filter((_, i) => i !== index));
  }

  function updateCriterion(index: number, field: keyof Criterion, value: string | number) {
    const updated = criteria.map((c, i) =>
      i === index ? { ...c, [field]: value } : c,
    );
    onChange(updated);
  }

  function loadDefaults() {
    onChange(getDefaultCriteria(domain));
  }

  function loadTemplate(template: Template) {
    const loaded = template.criteria.map((c) => ({
      name: c.name,
      weight: c.weight,
      hard_min: c.hard_min,
      description: c.description || "",
    }));
    onChange(loaded);
  }

  async function saveAsTemplate() {
    if (!templateName.trim() || criteria.length === 0) return;
    setSaving(true);
    try {
      const saved = await createTemplate(templateName, domain, "", criteria);
      setTemplates((prev) => [saved, ...prev]);
      setTemplateName("");
    } catch {
      // ignore
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold">Configure Criteria</h2>
        <p className="text-sm text-base-content/60 mt-1">
          Define evaluation criteria with weights (must sum to 100) and hard
          minimums.
        </p>
      </div>

      {/* Quick actions */}
      <div className="flex flex-wrap gap-2">
        <button className="btn btn-sm btn-outline" onClick={loadDefaults}>
          <Download size={14} /> Load defaults
        </button>
        {templates.length > 0 && (
          <div className="dropdown">
            <div tabIndex={0} className="btn btn-sm btn-outline">
              Load template
            </div>
            <ul
              tabIndex={0}
              className="dropdown-content menu bg-base-100 rounded-box z-10 w-56 p-2 shadow border border-base-300"
            >
              {templates.map((t) => (
                <li key={t.id}>
                  <a onClick={() => loadTemplate(t)}>{t.name}</a>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Criteria table */}
      <div className="overflow-x-auto">
        <table className="table table-sm">
          <thead>
            <tr>
              <th>Name</th>
              <th>Description</th>
              <th className="w-24">Weight</th>
              <th className="w-24">Hard Min</th>
              <th className="w-12"></th>
            </tr>
          </thead>
          <tbody>
            {criteria.map((c, i) => (
              <tr key={i}>
                <td>
                  <input
                    type="text"
                    className="input input-sm input-bordered w-full"
                    placeholder="e.g. Accuracy"
                    value={c.name}
                    onChange={(e) => updateCriterion(i, "name", e.target.value)}
                  />
                </td>
                <td>
                  <input
                    type="text"
                    className="input input-sm input-bordered w-full"
                    placeholder="What this measures"
                    value={c.description}
                    onChange={(e) => updateCriterion(i, "description", e.target.value)}
                  />
                </td>
                <td>
                  <input
                    type="number"
                    className="input input-sm input-bordered w-full"
                    min={0}
                    max={100}
                    value={c.weight}
                    onChange={(e) => updateCriterion(i, "weight", Number(e.target.value))}
                  />
                </td>
                <td>
                  <input
                    type="number"
                    className="input input-sm input-bordered w-full"
                    min={0}
                    max={100}
                    value={c.hard_min}
                    onChange={(e) => updateCriterion(i, "hard_min", Number(e.target.value))}
                  />
                </td>
                <td>
                  <button
                    className="btn btn-ghost btn-sm btn-circle"
                    onClick={() => removeCriterion(i)}
                  >
                    <Trash2 size={14} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between">
        <button className="btn btn-sm btn-ghost" onClick={addCriterion}>
          <Plus size={14} /> Add criterion
        </button>
        <span className={`text-sm font-mono ${weightsValid ? "text-success" : "text-error"}`}>
          Weight sum: {weightSum.toFixed(0)}/100
        </span>
      </div>

      {/* Threshold slider */}
      <div className="form-control">
        <label className="label">
          <span className="label-text">Global threshold: {threshold}</span>
        </label>
        <input
          type="range"
          className="range range-sm range-primary"
          min={0}
          max={100}
          value={threshold}
          onChange={(e) => onThresholdChange(Number(e.target.value))}
        />
      </div>

      {/* Save as template */}
      <div className="flex gap-2">
        <input
          type="text"
          className="input input-sm input-bordered flex-1"
          placeholder="Template name"
          value={templateName}
          onChange={(e) => setTemplateName(e.target.value)}
        />
        <button
          className="btn btn-sm btn-outline"
          onClick={saveAsTemplate}
          disabled={saving || !templateName.trim()}
        >
          <Save size={14} /> {saving ? "Saving..." : "Save template"}
        </button>
      </div>
    </div>
  );
}
