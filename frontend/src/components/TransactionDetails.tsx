import { useEffect, useState } from "react";
import { fetchInvestigation } from "../lib/api";
import type { Investigation, ReviewStatus, Transaction } from "../types";

interface Props { transaction: Transaction | null; onClose: () => void; onStatusChange: (status: ReviewStatus) => void; }
const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });
const driverCategories = new Set(["AMOUNT ANOMALY", "DEVICE ANOMALY", "LOCATION ANOMALY", "MERCHANT RISK"]);

export function TransactionDetails({ transaction, onClose, onStatusChange }: Props) {
  const [investigation, setInvestigation] = useState<Investigation | null>(null);
  useEffect(() => { if (transaction) { setInvestigation(null); fetchInvestigation(transaction.transaction_id).then(setInvestigation).catch(() => setInvestigation(null)); } }, [transaction]);
  if (!transaction) return null;
  const evidence = investigation?.evidence ?? [];
  const groups = [["RISK DRIVERS", evidence.filter((item) => driverCategories.has(item.category))], ["BEHAVIORAL SIGNALS", evidence.filter((item) => !driverCategories.has(item.category) && item.category !== "MODEL EVIDENCE")], ["MODEL EVIDENCE", evidence.filter((item) => item.category === "MODEL EVIDENCE")]] as const;
  return <aside className="details-panel" aria-label="Transaction investigation"><div className="panel-header"><div><p className="eyebrow">Transaction investigation</p><h2>{transaction.transaction_id}</h2></div><button className="icon-button" onClick={onClose} aria-label="Close investigation">×</button></div>
    <div className={`risk-gauge ${transaction.risk_level}`}><strong>{transaction.risk_score}</strong><span>RISK SCORE</span><em>{(transaction.fraud_probability * 100).toFixed(1)}% fraud probability</em></div>
    <div className="detail-grid"><div><span>Risk level</span><strong>{transaction.risk_level.toUpperCase()}</strong></div><div><span>Review status</span><strong>{transaction.status}</strong></div><div><span>Amount</span><strong>{currency.format(transaction.amount)}</strong></div><div><span>Model</span><strong>{transaction.model_name.replace(/_/g, " ")}</strong></div></div>
    <section className="evidence-groups"><p className="eyebrow">Why was this flagged?</p>{evidence.length ? groups.map(([title, items]) => items.length > 0 && <div className="evidence-group" key={title}><h3>{title}</h3>{items.map((item) => <p key={`${item.category}${item.detail}`}><b className={`severity ${item.severity}`} /><span><strong>{item.category}</strong>{item.detail}</span></p>)}</div>) : <p>Loading grounded evidence…</p>}</section>
    <section className="signal-box"><span>{investigation?.engine === "openai" ? "OpenAI investigation" : "Local RiskShield Investigation Engine"}</span><p>{investigation?.summary ?? "Preparing a local evidence summary."}</p><p>Recommendation: <b>{investigation?.recommended_action ?? transaction.status}</b> · Confidence: {investigation?.confidence ?? "—"}</p></section>
    <div className="decision-pipeline" aria-label="Investigation decision pipeline">{["DETECTED", "FEATURES", "ML SCORE", "EVIDENCE", "REVIEW", "ANALYST DECISION"].map((stage, index) => <span className={index === 5 ? "current" : ""} key={stage}>{stage}</span>)}</div>
    <div className="review-actions"><button onClick={() => onStatusChange("APPROVED")}>Approve</button><button onClick={() => onStatusChange("REVIEW")}>Review</button><button onClick={() => onStatusChange("HELD")}>Hold</button><button onClick={() => onStatusChange("RESOLVED")}>Resolve</button></div>
  </aside>;
}
