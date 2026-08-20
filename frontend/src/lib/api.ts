import type { ReviewStatus, Transaction } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export async function fetchTransactions(): Promise<Transaction[]> {
  const response = await fetch(`${API_BASE_URL}/transactions`);
  if (!response.ok) throw new Error("Unable to load transactions from the RiskShield API.");
  return response.json() as Promise<Transaction[]>;
}

export async function fetchReviewQueue(): Promise<Transaction[]> {
  const response = await fetch(`${API_BASE_URL}/reviews`);
  if (!response.ok) throw new Error("Unable to load the human review queue.");
  return response.json() as Promise<Transaction[]>;
}

export async function updateReviewStatus(transactionId: string, status: ReviewStatus): Promise<Transaction> {
  const response = await fetch(`${API_BASE_URL}/transactions/${transactionId}/status`, {
    method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status }),
  });
  if (!response.ok) throw new Error("Unable to update the investigation status.");
  return response.json() as Promise<Transaction>;
}
