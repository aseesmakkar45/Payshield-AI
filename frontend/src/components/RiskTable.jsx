import React from 'react';

export default function RiskTable({ transactions, onSelect }) {
  const sorted = [...transactions]
    .sort((a, b) => (b.risk_score || 0) - (a.risk_score || 0))
    .slice(0, 30);

  if (sorted.length === 0) {
    return <div style={{ padding: 20, textAlign: 'center', color: 'var(--text-muted)' }}>No data</div>;
  }

  return (
    <div style={{ overflowX: 'auto' }}>
      <table className="risk-table">
        <thead>
          <tr>
            <th>User</th>
            <th>Receiver</th>
            <th>Amount</th>
            <th>Risk Score</th>
            <th>Level</th>
            <th>ML</th>
            <th>Behavior</th>
            <th>Graph</th>
            <th>Rules</th>
            <th>Latency</th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((txn, i) => {
            const riskLevel = (txn.risk_level || 'LOW').toLowerCase();
            return (
              <tr key={i} onClick={() => onSelect(txn)} style={{ cursor: 'pointer' }}>
                <td style={{ fontWeight: 600, fontSize: '0.8rem' }}>{txn.transaction?.user_id}</td>
                <td style={{ fontSize: '0.8rem' }}>{txn.transaction?.receiver_id}</td>
                <td style={{ fontWeight: 600 }}>₹{(txn.transaction?.amount || 0).toLocaleString()}</td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <div className="score-bar">
                      <div className="score-bar-fill" style={{
                        width: `${(txn.risk_score || 0) * 100}%`,
                        background: riskLevel === 'low' ? 'var(--risk-low)' :
                          riskLevel === 'medium' ? 'var(--risk-medium)' : 'var(--risk-high)',
                      }} />
                    </div>
                    <span style={{ fontSize: '0.8rem', fontWeight: 600 }}>
                      {((txn.risk_score || 0) * 100).toFixed(0)}
                    </span>
                  </div>
                </td>
                <td><span className={`risk-badge ${riskLevel}`}>{txn.risk_level}</span></td>
                <td style={{ fontSize: '0.8rem' }}>{((txn.scores?.ml_score || 0) * 100).toFixed(0)}</td>
                <td style={{ fontSize: '0.8rem' }}>{((txn.scores?.behavior_score || 0) * 100).toFixed(0)}</td>
                <td style={{ fontSize: '0.8rem' }}>{((txn.scores?.graph_score || 0) * 100).toFixed(0)}</td>
                <td style={{ fontSize: '0.8rem' }}>{((txn.scores?.rule_score || 0) * 100).toFixed(0)}</td>
                <td style={{ fontSize: '0.8rem', color: 'var(--primary)' }}>{txn.latency_ms}ms</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
