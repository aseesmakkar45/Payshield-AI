import React, { useState } from 'react';

const SCENARIOS = [
  { id: 'normal_day', label: '✅ Normal Payment', desc: 'Regular ₹500 transaction' },
  { id: 'amount_spike', label: '💰 Amount Spike', desc: '10x average amount' },
  { id: 'burst_attack', label: '⚡ Burst Attack', desc: '5 rapid transactions' },
  { id: 'fraud_ring', label: '🔴 Fraud Ring', desc: 'Circular money flow' },
  { id: 'sleeper_activation', label: '👻 Sleeper', desc: 'Dormant account wakes up' },
];

export default function ScenarioPanel({ onTrigger }) {
  const [active, setActive] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleClick = async (scenarioId) => {
    setActive(scenarioId);
    setLoading(true);
    await onTrigger(scenarioId);
    setLoading(false);
    setTimeout(() => setActive(null), 2000);
  };

  return (
    <div style={{ marginBottom: 20 }}>
      <div style={{
        fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-secondary)',
        marginBottom: 10, textTransform: 'uppercase', letterSpacing: '0.5px',
      }}>
        🎮 Demo Scenarios — Click to simulate
      </div>
      <div className="scenario-panel">
        {SCENARIOS.map(s => (
          <button
            key={s.id}
            className={`scenario-btn ${active === s.id ? 'active' : ''}`}
            onClick={() => handleClick(s.id)}
            disabled={loading}
            title={s.desc}
          >
            {active === s.id && loading ? '⏳' : ''} {s.label}
          </button>
        ))}
      </div>
    </div>
  );
}
