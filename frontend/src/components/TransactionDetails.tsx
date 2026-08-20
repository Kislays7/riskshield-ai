import type { ReviewStatus, Transaction } from "../types";

interface TransactionDetailsProps {
  transaction: Transaction | null;
  onClose: () => void;
  onStatusChange: (status: ReviewStatus) => void;
}

const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });

export function TransactionDetails({ transaction, onClose, onStatusChange }: TransactionDetailsProps) {
  if (!transaction) return null;
  return <aside className="details-panel" aria-label="Transaction details">
    <div className="panel-header"><div><p className="eyebrow">Human investigation</p><h2>{transaction.transaction_id}</h2></div><button className="icon-button" onClick={onClose} aria-label="Close details">×</button></div>
    <div className="amount-line">{currency.format(transaction.amount)} <span>Score {transaction.risk_score}/100 · {transaction.risk_level.toUpperCase()} · {(transaction.fraud_probability * 100).toFixed(0)}% probability</span></div>
    <div className="detail-grid"><div><span>Customer</span><strong>{transaction.user_id}</strong></div><div><span>Merchant</span><strong>{transaction.merchant_category}</strong></div><div><span>Payment</span><strong>{transaction.payment_method}</strong></div><div><span>Review status</span><strong>{transaction.status}</strong></div></div>
    <section className="reason-list"><p className="eyebrow">Model-derived risk factors</p>{transaction.risk_factors.map((reason) => <p key={reason}>• {reason}</p>)}</section>
    {transaction.contextual_signals.length > 0 && <section className="reason-list"><p className="eyebrow">Rule-based contextual signals</p>{transaction.contextual_signals.map((signal) => <p key={signal}>• {signal}</p>)}</section>}
    <section className="signal-box"><span>Recommended action</span><p>{transaction.risk_level === "high" ? "HOLD FOR HUMAN INVESTIGATION" : transaction.risk_level === "medium" ? "SEND FOR ADDITIONAL REVIEW" : "APPROVE WITH STANDARD MONITORING"}</p><p>Model: {transaction.model_name.replaceAll("_", " ")} · threshold {(transaction.decision_threshold * 100).toFixed(0)}%</p></section>
    <div className="review-actions"><button onClick={() => onStatusChange("APPROVED")}>Approve</button><button onClick={() => onStatusChange("HELD")}>Hold</button><button onClick={() => onStatusChange("RESOLVED")}>Resolve</button></div>
  </aside>;
}
