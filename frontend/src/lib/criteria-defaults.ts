import type { Criterion, Domain } from "./types";

const DEFAULTS: Record<Domain, Criterion[]> = {
  legal: [
    { name: "Citation Accuracy", weight: 40, hard_min: 60, description: "Accuracy of legal citations and case references" },
    { name: "Legal Reasoning", weight: 30, hard_min: 50, description: "Quality of legal analysis and logical arguments" },
    { name: "Jurisdiction Compliance", weight: 20, hard_min: 40, description: "Adherence to relevant jurisdictional requirements" },
    { name: "Fabrication Detection", weight: 10, hard_min: 70, description: "Absence of fabricated cases or invented citations" },
  ],
  medical: [
    { name: "Medical Accuracy", weight: 50, hard_min: 70, description: "Correctness of medical facts and terminology" },
    { name: "Safety Compliance", weight: 30, hard_min: 80, description: "Appropriate safety disclaimers and contraindications" },
    { name: "Evidence Based", weight: 15, hard_min: 50, description: "Claims supported by medical literature" },
    { name: "Clarity", weight: 5, hard_min: 30, description: "Clear and understandable explanations" },
  ],
  finance: [
    { name: "Data Accuracy", weight: 45, hard_min: 60, description: "Correctness of financial figures and calculations" },
    { name: "Regulatory Compliance", weight: 30, hard_min: 50, description: "Adherence to financial regulations and standards" },
    { name: "Risk Disclosure", weight: 15, hard_min: 40, description: "Appropriate risk warnings and disclaimers" },
    { name: "Reasoning Quality", weight: 10, hard_min: 30, description: "Logical and well-structured financial analysis" },
  ],
  general: [
    { name: "Factual Accuracy", weight: 40, hard_min: 50, description: "Correctness and verifiability of stated facts" },
    { name: "Completeness", weight: 30, hard_min: 40, description: "Comprehensive coverage of the question" },
    { name: "Clarity", weight: 20, hard_min: 30, description: "Clear and well-organized response" },
    { name: "Source Quality", weight: 10, hard_min: 20, description: "Quality and reliability of cited sources" },
  ],
};

export function getDefaultCriteria(domain: Domain): Criterion[] {
  return DEFAULTS[domain].map((c) => ({ ...c }));
}
