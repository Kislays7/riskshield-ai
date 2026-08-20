import { useEffect, useMemo, useState } from "react";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

import { TransactionDetails } from "./components/TransactionDetails";
import { fetchReviewQueue, fetchTransactions, updateReviewStatus } from "./lib/api";
import type { ReviewStatus, RiskLevel, Transaction } from "./types";

const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });
const colors: Record<RiskLevel, string> = { low: "#3bd3a3", medium: "#ffbd59", high: "#ff5d72" };

function App() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [reviewQueue, setReviewQueue] = useState<Transaction[]>([]);
  const [selected, setSelected] = useState<Transaction | null>(null);
  const [error, setError] = useState<string | null>(null);
  const load = () => Promise.all([fetchTransactions(), fetchReviewQueue()]).then(([all, queue]) => { setTransactions(all); setReviewQueue(queue); }).catch((requestError: Error) => setError(requestError.message));
  useEffect(() => { void load(); }, []);
  const distribution = useMemo(() => (["low", "medium", "high"] as RiskLevel[]).map((level) => ({ name: `${level[0].toUpperCase()}${level.slice(1)} risk`, value: transactions.filter((item) => item.risk_level === level).length, level })), [transactions]);
  const applyStatus = async (status: ReviewStatus) => { if (!selected) return; try { const updated = await updateReviewStatus(selected.transaction_id, status); setSelected(updated); await load(); } catch (requestError) { setError((requestError as Error).message); } };

  return <main className="app-shell">
    <nav className="sidebar"><div className="brand"><span className="brand-mark">◆</span><span>RiskShield <b>AI</b></span></div><div className="nav-item active">Overview</div><div className="nav-item">Transactions</div><div className="nav-item">Review Queue <span className="nav-count">{reviewQueue.length}</span></div><div className="nav-item">Risk models</div><div className="sidebar-footer"><span className="status-dot" />ML prototype active</div></nav>
    <section className="content">
      <header className="topbar"><div><p className="eyebrow">Payment intelligence · synthetic-data prototype</p><h1>Risk command center</h1></div><div className="live-badge"><span className="status-dot" />Human review enabled</div></header>
      {error && <div className="api-notice">{error} Start the backend to populate the dashboard.</div>}
      <section className="metrics"><article className="metric-card"><span>Total transactions</span><strong>{transactions.length.toLocaleString()}</strong><small>SQLite-backed development feed</small></article><article className="metric-card alert"><span>Human review queue</span><strong>{reviewQueue.length}</strong><small>HELD and REVIEW cases</small></article><article className="metric-card"><span>Average risk score</span><strong>{transactions.length ? Math.round(transactions.reduce((total, item) => total + item.risk_score, 0) / transactions.length) : "—"}</strong><small>ML probability normalized to 0–100</small></article></section>
      <section className="dashboard-grid"><article className="card distribution-card"><div className="card-heading"><div><p className="eyebrow">Portfolio view</p><h2>Risk distribution</h2></div><span>Development feed</span></div><div className="chart-wrap"><ResponsiveContainer width="100%" height={220}><PieChart><Pie data={distribution} dataKey="value" nameKey="name" innerRadius={62} outerRadius={88} paddingAngle={5}>{distribution.map((item) => <Cell key={item.level} fill={colors[item.level]} />)}</Pie><Tooltip /></PieChart></ResponsiveContainer><div className="chart-center"><strong>{transactions.length}</strong><span>payments</span></div></div><div className="legend">{distribution.map((item) => <span key={item.level}><i style={{ background: colors[item.level] }} />{item.name}: {item.value}</span>)}</div></article><article className="card intelligence-card"><p className="eyebrow">Decision support</p><h2>Human review queue</h2><p>High-risk payments are held for investigation. Medium-risk payments are routed for additional review.</p><div className="signal-row"><span>Open cases</span><strong>{reviewQueue.length} cases</strong></div><button onClick={() => setSelected(reviewQueue[0] ?? null)}>Open next case <span>→</span></button></article></section>
      <section className="card transaction-card"><div className="card-heading"><div><p className="eyebrow">Review queue</p><h2>Investigation worklist</h2></div><span>{reviewQueue.length} open records</span></div><div className="table-wrap"><table><thead><tr><th>Transaction</th><th>Amount</th><th>Risk score</th><th>Risk level</th><th>Status</th><th>Action</th></tr></thead><tbody>{reviewQueue.map((transaction) => <tr key={transaction.transaction_id}><td><strong>{transaction.transaction_id}</strong><small>{transaction.merchant_category} · {transaction.payment_method}</small></td><td>{currency.format(transaction.amount)}</td><td><div className="score"><i style={{ width: `${transaction.risk_score}%`, background: colors[transaction.risk_level] }} />{transaction.risk_score}</div></td><td><span className={`risk-pill ${transaction.risk_level}`}>{transaction.risk_level}</span></td><td><span className="risk-pill medium">{transaction.status}</span></td><td><button className="view-button" onClick={() => setSelected(transaction)}>Investigate</button></td></tr>)}</tbody></table></div></section>
      <section className="card transaction-card"><div className="card-heading"><div><p className="eyebrow">Transaction overview</p><h2>Recent payments</h2></div><span>{transactions.length} records</span></div><div className="table-wrap"><table><thead><tr><th>Transaction</th><th>Merchant</th><th>Amount</th><th>Risk score</th><th>Status</th><th /></tr></thead><tbody>{transactions.map((transaction) => <tr key={transaction.transaction_id}><td><strong>{transaction.transaction_id}</strong><small>{transaction.location} · {transaction.payment_method}</small></td><td>{transaction.merchant_category}</td><td>{currency.format(transaction.amount)}</td><td><div className="score"><i style={{ width: `${transaction.risk_score}%`, background: colors[transaction.risk_level] }} />{transaction.risk_score}</div></td><td><span className={`risk-pill ${transaction.risk_level}`}>{transaction.status}</span></td><td><button className="view-button" onClick={() => setSelected(transaction)}>Review</button></td></tr>)}</tbody></table></div></section>
    </section>
    <TransactionDetails transaction={selected} onClose={() => setSelected(null)} onStatusChange={applyStatus} />
  </main>;
}

export default App;
