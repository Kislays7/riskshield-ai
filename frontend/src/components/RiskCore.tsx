import { useMemo, useState } from "react";
import type { PointerEvent } from "react";
import type { RiskLevel, Transaction } from "../types";

interface Props { transactions: Transaction[]; onSelect: (transaction: Transaction) => void; }
const levels: RiskLevel[] = ["low", "medium", "high"];
const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });

export function RiskCore({ transactions, onSelect }: Props) {
  const [focused, setFocused] = useState<Transaction | null>(null);
  const nodes = useMemo(() => levels.flatMap((level) => transactions.filter((item) => item.risk_level === level).slice(0, 3).map((transaction, index) => ({ transaction, level, index }))), [transactions]);
  const parallax = (event: PointerEvent<HTMLDivElement>) => { if (event.pointerType !== "mouse") return; const bounds = event.currentTarget.getBoundingClientRect(); const x = (event.clientX - bounds.left) / bounds.width - .5; const y = (event.clientY - bounds.top) / bounds.height - .5; event.currentTarget.style.setProperty("--px", `${x * 10}px`); event.currentTarget.style.setProperty("--py", `${y * -10}px`); event.currentTarget.style.setProperty("--rx", `${y * -2}deg`); event.currentTarget.style.setProperty("--ry", `${x * 2}deg`); };
  return <article className="card risk-core-card reveal-card"><div className="card-heading"><div><p className="eyebrow">Detect · Interactive topology</p><h2>Risk Core</h2></div><span>Live synthetic signals</span></div>
    <div className="risk-core" onPointerMove={parallax} onPointerLeave={(event) => { ["--px", "--py", "--rx", "--ry"].forEach((property) => event.currentTarget.style.setProperty(property, "0")); }} aria-label="Interactive transaction risk network"><div className="core-orbit orbit-one" /><div className="core-orbit orbit-two" /><div className="core-orbit orbit-three" /><i className="core-connector connector-one" /><i className="core-connector connector-two" /><i className="core-connector connector-three" /><div className="core-center"><b>{transactions.length}</b><span>AI RISK<br />ENGINE</span></div>{nodes.map(({ transaction, level, index }, position) => <button key={transaction.transaction_id} className={`risk-node ${level} node-${position} ${focused?.transaction_id === transaction.transaction_id ? "focused" : ""}`} aria-label={`Select ${transaction.transaction_id}`} onClick={() => setFocused(transaction)}><i /><span>{transaction.risk_score}</span></button>)}</div>
    {focused ? <div className={`node-inspector ${focused.risk_level}`}><div><p>SELECTED SIGNAL</p><strong>{focused.transaction_id}</strong><span>{currency.format(focused.amount)} · {focused.risk_level.toUpperCase()} RISK</span></div><div className="node-score"><b>{focused.risk_score}</b><small>{(focused.fraud_probability * 100).toFixed(0)}% probability</small></div><button onClick={() => onSelect(focused)}>Investigate →</button></div> : <div className="core-hint">Select any orbiting transaction node to inspect real ML results.</div>}
    <div className="core-legend">{levels.map((level) => <span key={level}><i className={level} />{level.toUpperCase()} <b>{transactions.filter((item) => item.risk_level === level).length}</b></span>)}</div></article>;
}
