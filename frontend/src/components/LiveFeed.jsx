import React from 'react';

export default function LiveFeed({ transactions, onSelect }) {
  const sorted = [...transactions].reverse().slice(0, 30);

  if (sorted.length === 0) {
    return (
      <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
        No transactions yet. Trigger a scenario to start.
      </div>
    );
  }

  return (
    <div className="feed-list">
      {sorted.map((txn, i) => {
        const riskLevel = (txn.risk_level || 'LOW').toLowerCase();
        return (
          <div key={i} className="feed-item" onClick={() => onSelect(txn)}>
            <div className="feed-item-left">
              <div className="feed-user">
                {txn.transaction?.user_id || 'Unknown'} → {txn.transaction?.receiver_id || 'Unknown'}
              </div>
              <div className="feed-detail">
                {txn.scenario && txn.scenario !== 'normal' ? `🎯 ${txn.scenario}` : ''} • {txn.latency_ms || 0}ms
              </div>
            </div>
            <div className="feed-item-right">
              <div className="feed-amount" style={{
                color: riskLevel === 'low' ? 'var(--text-primary)' : riskLevel === 'medium' ? 'var(--risk-medium)' : 'var(--risk-high)',
              }}>
                ₹{(txn.transaction?.amount || 0).toLocaleString()}
              </div>
              <span className={`risk-badge ${riskLevel}`}>
                {txn.risk_level}
              </span>
            </div>
          </div>
        );
      })}
    </div>
  );
}
