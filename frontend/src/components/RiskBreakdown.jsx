import React from 'react';

export default function RiskBreakdown({ transaction }) {
  if (!transaction) {
    return (
      <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
        Click a transaction to see its risk breakdown
      </div>
    );
  }

  const scores = transaction.scores || {};
  const explanations = transaction.explanations || [];

  const scoreItems = [
    { label: 'ML Engine', score: scores.ml_score || 0, weight: '40%', color: '#1e90ff', icon: '🤖' },
    { label: 'Behavior', score: scores.behavior_score || 0, weight: '30%', color: '#ffa502', icon: '🧠' },
    { label: 'Graph', score: scores.graph_score || 0, weight: '20%', color: '#a55eea', icon: '🕸️' },
    { label: 'Rules', score: scores.rule_score || 0, weight: '10%', color: '#2ed573', icon: '📋' },
  ];

  const getBarColor = (score) => {
    if (score < 0.3) return 'var(--risk-low)';
    if (score < 0.6) return 'var(--risk-medium)';
    return 'var(--risk-high)';
  };

  return (
    <div>
      {/* Overall score */}
      <div style={{
        textAlign: 'center', padding: '16px 0', marginBottom: 16,
        borderBottom: '1px solid var(--border-light)',
      }}>
        <div style={{
          fontSize: '2.5rem', fontWeight: 800,
          color: getBarColor(transaction.risk_score || 0),
        }}>
          {((transaction.risk_score || 0) * 100).toFixed(0)}
        </div>
        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
          Overall Risk Score • <span style={{ fontWeight: 600 }}>{transaction.risk_level}</span>
        </div>
        <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: 4 }}>
          {transaction.action_description || ''}
        </div>
      </div>

      {/* Score breakdown */}
      <div className="breakdown-grid">
        {scoreItems.map(item => (
          <div key={item.label} className="breakdown-item">
            <div className="breakdown-label">{item.icon} {item.label} ({item.weight})</div>
            <div className="breakdown-score" style={{ color: item.color }}>
              {(item.score * 100).toFixed(0)}
            </div>
            <div className="breakdown-bar">
              <div className="breakdown-bar-fill" style={{
                width: `${item.score * 100}%`,
                background: item.color,
              }} />
            </div>
          </div>
        ))}
      </div>

      {/* Explanations */}
      {explanations.length > 0 && (
        <div style={{ marginTop: 16 }}>
          <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 10 }}>
            Top Explanations
          </div>
          <div className="explanation-list">
            {explanations.map((exp, i) => {
              const sourceColor = {
                ml: '#1e90ff', behavior: '#ffa502', graph: '#a55eea', rules: '#2ed573',
              }[exp.source] || 'var(--text-muted)';

              return (
                <div key={i} className="explanation-item">
                  <div className="explanation-icon" style={{ background: sourceColor, color: 'white' }}>
                    {i + 1}
                  </div>
                  <div>
                    <div className="explanation-text">{exp.reason}</div>
                    <div className="explanation-source">
                      {exp.source} • weight: {(exp.weight * 100).toFixed(0)}%
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Triggered rules */}
      {transaction.triggered_rules?.length > 0 && (
        <div style={{ marginTop: 16 }}>
          <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8 }}>
            Triggered Rules
          </div>
          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
            {transaction.triggered_rules.map((rule, i) => (
              <span key={i} style={{
                padding: '4px 10px', borderRadius: 'var(--radius-full)',
                background: 'var(--risk-high-bg)', color: 'var(--risk-high)',
                fontSize: '0.72rem', fontWeight: 600,
              }}>
                {rule}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Transaction info */}
      <div style={{
        marginTop: 16, padding: 12, background: 'var(--bg-primary)',
        borderRadius: 'var(--radius-sm)', fontSize: '0.75rem', color: 'var(--text-muted)',
      }}>
        {transaction.transaction?.user_id} → {transaction.transaction?.receiver_id} •
        ₹{(transaction.transaction?.amount || 0).toLocaleString()} •
        {transaction.latency_ms}ms
      </div>
    </div>
  );
}
