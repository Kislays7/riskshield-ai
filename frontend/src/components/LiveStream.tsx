import type { Transaction } from "../types";

interface Props { transactions: Transaction[]; onSelect: (transaction: Transaction) => void; }
const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });

export function LiveStream({ transactions, onSelect }: Props) {
  const latest = transactions.slice(0, 5);
  const urgent = latest.find((item) => item.risk_level === "high");
  return <article className="card stream-card">
    <div className="card-heading"><div><p className="eyebrow"><span className="pulse-dot" />Synthetic activity</p><h2>Live transaction stream</h2></div><span>DEMO ONLY</span></div>
    {urgent && <button className="stream-alert" onClick={() => onSelect(urgent)}><b>HIGH-RISK TRANSACTION DETECTED</b><span>{urgent.transaction_id} · Score {urgent.risk_score} · {(urgent.fraud_probability * 100).toFixed(0)}%</span><em>Investigate →</em></button>}
    <div className="stream-list">{latest.map((item) => <button className="stream-row" key={item.transaction_id} onClick={() => onSelect(item)}><time>{new Date(item.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</time><strong>{item.transaction_id}</strong><span>{currency.format(item.amount)}</span><i className={item.risk_level}>{item.risk_level} · {item.risk_score}</i></button>)}</div>
  </article>;
}
