export type RiskLevel = "low" | "medium" | "high";
export type ReviewStatus = "APPROVED" | "REVIEW" | "HELD" | "RESOLVED";

export interface Transaction {
  transaction_id: string;
  user_id: string;
  amount: number;
  timestamp: string;
  merchant_category: string;
  payment_method: string;
  device_id: string;
  location: string;
  account_age: number;
  failed_attempts: number;
  transactions_last_10min: number;
  transactions_last_hour: number;
  average_transaction_amount: number;
  device_change: boolean;
  location_change: boolean;
  distance_from_normal_location: number;
  unusual_transaction_time: boolean | null;
  new_account_indicator: boolean | null;
  previous_chargebacks: number;
  fraud_label: boolean | null;
  risk_score: number;
  risk_level: RiskLevel;
  risk_reasons: string[];
  fraud_probability: number;
  risk_factors: string[];
  contextual_signals: string[];
  status: ReviewStatus;
  model_name: string;
  decision_threshold: number;
}

export interface Investigation {
  transaction_id: string; risk_level: RiskLevel; risk_score: number; fraud_probability: number; status: ReviewStatus;
  model_name: string; decision_threshold: number; engine: "local_evidence" | "openai"; summary: string;
  key_findings: string[]; recommended_action: "APPROVE" | "REVIEW" | "HOLD"; confidence: "LOW" | "MEDIUM" | "HIGH";
  evidence: { category: string; severity: RiskLevel; detail: string }[]; ai_generated: boolean;
}
