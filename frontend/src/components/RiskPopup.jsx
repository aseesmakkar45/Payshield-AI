import React, { useState, useEffect } from 'react';

export default function RiskPopup({ riskResult, paymentData, onProceed, onCancel }) {
  const [countdown, setCountdown] = useState(
    riskResult.risk_level === 'HIGH' || riskResult.risk_level === 'CRITICAL' ? 5 : 0
  );
  const [canProceed, setCanProceed] = useState(
    riskResult.risk_level === 'MEDIUM'
  );

  useEffect(() => {
    if (countdown > 0) {
      const timer = setInterval(() => {
        setCountdown(prev => {
          if (prev <= 1) {
            setCanProceed(true);
            clearInterval(timer);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
      return () => clearInterval(timer);
    }
  }, []);

  const isHigh = riskResult.risk_level === 'HIGH' || riskResult.risk_level === 'CRITICAL';
  const isCritical = riskResult.risk_level === 'CRITICAL';

  const bgColor = isHigh ? 'var(--risk-high-bg)' : 'var(--risk-medium-bg)';
  const accentColor = isHigh ? 'var(--risk-high)' : 'var(--risk-medium)';
  const icon = isCritical ? '🚨' : isHigh ? '⚠️' : '💡';
  const title = isCritical ? 'High Risk Detected' : isHigh ? 'Suspicious Activity' : 'Review Payment';

  return (
    <div className="slide-up" style={{
      position: 'absolute',
      bottom: 0,
      left: 0,
      right: 0,
      background: 'white',
      borderRadius: '24px 24px 0 0',
      boxShadow: '0 -10px 40px rgba(0,0,0,0.15)',
      padding: '24px 20px',
      zIndex: 50,
    }}>
      {/* Handle bar */}
      <div style={{
        width: 40, height: 4, background: '#ddd', borderRadius: 2,
        margin: '0 auto 20px',
      }} />

      {/* Risk header */}
      <div style={{
        display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16,
      }}>
        <div style={{
          width: 48, height: 48, borderRadius: '50%',
          background: bgColor, display: 'flex', alignItems: 'center',
          justifyContent: 'center', fontSize: '1.5rem',
        }}>
          {icon}
        </div>
        <div>
          <div style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)' }}>
            {title}
          </div>
          <div style={{ fontSize: '0.82rem', color: accentColor, fontWeight: 600 }}>
            Risk Score: {(riskResult.risk_score * 100).toFixed(0)}% • {riskResult.risk_level}
          </div>
        </div>
      </div>

      {/* Risk meter */}
      <div style={{
        width: '100%', height: 8, background: '#eee', borderRadius: 4,
        marginBottom: 20, overflow: 'hidden',
      }}>
        <div style={{
          width: `${riskResult.risk_score * 100}%`,
          height: '100%', borderRadius: 4,
          background: isHigh
            ? 'linear-gradient(90deg, #ff9800, #f44336)'
            : 'linear-gradient(90deg, #00c853, #ff9800)',
          transition: 'width 1s ease',
        }} />
      </div>

      {/* Payment summary */}
      <div style={{
        padding: 14, background: 'var(--bg-primary)', borderRadius: 'var(--radius-md)',
        marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center',
      }}>
        <div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>To {paymentData?.receiver_id}</div>
          <div style={{ fontSize: '1.3rem', fontWeight: 700 }}>₹{paymentData?.amount?.toLocaleString()}</div>
        </div>
        <div style={{
          padding: '4px 10px', borderRadius: 'var(--radius-full)',
          background: bgColor, color: accentColor,
          fontSize: '0.7rem', fontWeight: 700,
        }}>
          {riskResult.risk_level}
        </div>
      </div>

      {/* Explanations */}
      <div style={{ marginBottom: 20 }}>
        <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 10 }}>
          Why this alert?
        </div>
        {(riskResult.explanations || []).slice(0, 3).map((exp, i) => (
          <div key={i} style={{
            display: 'flex', alignItems: 'flex-start', gap: 10,
            padding: '10px 12px', borderRadius: 'var(--radius-sm)',
            background: i === 0 ? bgColor : 'var(--bg-primary)',
            marginBottom: 6,
          }}>
            <div style={{
              width: 22, height: 22, borderRadius: '50%',
              background: accentColor, color: 'white',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '0.7rem', fontWeight: 700, flexShrink: 0,
            }}>
              {i + 1}
            </div>
            <div>
              <div style={{ fontSize: '0.83rem', color: 'var(--text-primary)', lineHeight: 1.4 }}>
                {exp.reason}
              </div>
              <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)', marginTop: 2 }}>
                Source: {exp.source}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Score breakdown mini */}
      {riskResult.scores && (
        <div style={{
          display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 6,
          marginBottom: 20,
        }}>
          {[
            { label: 'ML', score: riskResult.scores.ml_score, color: '#1e90ff' },
            { label: 'Behavior', score: riskResult.scores.behavior_score, color: '#ffa502' },
            { label: 'Graph', score: riskResult.scores.graph_score, color: '#a55eea' },
            { label: 'Rules', score: riskResult.scores.rule_score, color: '#2ed573' },
          ].map(s => (
            <div key={s.label} style={{
              textAlign: 'center', padding: 8, background: 'var(--bg-primary)',
              borderRadius: 'var(--radius-sm)',
            }}>
              <div style={{ fontSize: '1rem', fontWeight: 700, color: s.color }}>
                {(s.score * 100).toFixed(0)}
              </div>
              <div style={{ fontSize: '0.6rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                {s.label}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Actions */}
      <div style={{ display: 'flex', gap: 10 }}>
        <button onClick={onCancel} style={{
          flex: 1, padding: 14, border: '1.5px solid var(--border)',
          borderRadius: 'var(--radius-lg)', background: 'white',
          fontSize: '0.9rem', fontWeight: 600, cursor: 'pointer',
          fontFamily: 'var(--font)', color: 'var(--text-primary)',
        }}>
          Cancel
        </button>
        <button
          onClick={onProceed}
          disabled={!canProceed}
          style={{
            flex: 2, padding: 14, border: 'none',
            borderRadius: 'var(--radius-lg)',
            background: canProceed
              ? (isHigh ? 'linear-gradient(135deg, #ff6b6b, #f44336)' : 'linear-gradient(135deg, #ff9800, #f57c00)')
              : '#ccc',
            color: 'white', fontSize: '0.9rem', fontWeight: 700,
            cursor: canProceed ? 'pointer' : 'not-allowed',
            fontFamily: 'var(--font)',
            transition: 'all 0.2s ease',
          }}
        >
          {!canProceed ? `Wait ${countdown}s...` : 'Continue Anyway'}
        </button>
      </div>

      {isCritical && (
        <div style={{
          textAlign: 'center', marginTop: 12, fontSize: '0.72rem',
          color: 'var(--risk-high)', fontWeight: 500,
        }}>
          🛡️ This transaction has been flagged for enhanced monitoring
        </div>
      )}
    </div>
  );
}
