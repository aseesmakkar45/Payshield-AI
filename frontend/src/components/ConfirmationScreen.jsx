import React from 'react';

export default function ConfirmationScreen({ paymentResult, paymentData, onNewPayment }) {
  if (!paymentResult) return null;

  const payment = paymentResult.payment || {};
  const isSuccess = payment.status === 'SUCCESS';
  const riskLevel = paymentResult.risk_level || 'LOW';

  return (
    <div className="fade-in" style={{
      display: 'flex', flexDirection: 'column', alignItems: 'center',
      padding: '40px 20px', textAlign: 'center',
    }}>
      {/* Status icon */}
      <div style={{
        width: 80, height: 80, borderRadius: '50%',
        background: isSuccess
          ? 'linear-gradient(135deg, #e8f5e9, #c8e6c9)'
          : 'linear-gradient(135deg, #ffebee, #ffcdd2)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        marginBottom: 20, fontSize: '2.2rem',
      }}>
        {isSuccess ? '✅' : '❌'}
      </div>

      <div style={{
        fontSize: '1.3rem', fontWeight: 700,
        color: isSuccess ? 'var(--risk-low)' : 'var(--risk-high)',
        marginBottom: 6,
      }}>
        {isSuccess ? 'Payment Successful!' : 'Payment Failed'}
      </div>

      <div style={{
        fontSize: '2rem', fontWeight: 800, color: 'var(--text-primary)',
        marginBottom: 4,
      }}>
        ₹{paymentData?.amount?.toLocaleString()}
      </div>

      <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: 24 }}>
        To {paymentData?.receiver_id}
      </div>

      {/* Details card */}
      <div style={{
        width: '100%', background: 'var(--bg-primary)',
        borderRadius: 'var(--radius-md)', padding: 16,
        marginBottom: 20,
      }}>
        <DetailRow label="UPI Reference" value={payment.upi_reference || '—'} />
        <DetailRow label="Status" value={payment.status || '—'} />
        <DetailRow label="Risk Level" value={riskLevel} color={
          riskLevel === 'LOW' ? 'var(--risk-low)' : riskLevel === 'MEDIUM' ? 'var(--risk-medium)' : 'var(--risk-high)'
        } />
        <DetailRow label="Risk Score" value={`${(paymentResult.risk_score * 100).toFixed(1)}%`} />
        <DetailRow label="Processing Time" value={`${payment.processing_time_ms || 0}ms`} />
        <DetailRow label="AI Latency" value={`${paymentResult.latency_ms || 0}ms`} />
      </div>

      {/* Score breakdown */}
      {paymentResult.scores && (
        <div style={{
          width: '100%', display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)',
          gap: 8, marginBottom: 24,
        }}>
          {[
            { label: 'ML', score: paymentResult.scores.ml_score, color: '#1e90ff' },
            { label: 'Behavior', score: paymentResult.scores.behavior_score, color: '#ffa502' },
            { label: 'Graph', score: paymentResult.scores.graph_score, color: '#a55eea' },
            { label: 'Rules', score: paymentResult.scores.rule_score, color: '#2ed573' },
          ].map(s => (
            <div key={s.label} style={{
              padding: 10, background: 'var(--bg-primary)',
              borderRadius: 'var(--radius-sm)', textAlign: 'center',
            }}>
              <div style={{ fontSize: '1.1rem', fontWeight: 700, color: s.color }}>
                {(s.score * 100).toFixed(0)}
              </div>
              <div style={{ fontSize: '0.6rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                {s.label}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* New payment button */}
      <button onClick={onNewPayment} style={{
        width: '100%', padding: 16,
        background: 'linear-gradient(135deg, #00BAF2, #0095c8)',
        color: 'white', border: 'none', borderRadius: 'var(--radius-lg)',
        fontSize: '1rem', fontWeight: 700, cursor: 'pointer',
        fontFamily: 'var(--font)',
      }}>
        Make Another Payment
      </button>
    </div>
  );
}

function DetailRow({ label, value, color }) {
  return (
    <div style={{
      display: 'flex', justifyContent: 'space-between', padding: '8px 0',
      borderBottom: '1px solid var(--border-light)',
    }}>
      <span style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>{label}</span>
      <span style={{
        fontSize: '0.82rem', fontWeight: 600,
        color: color || 'var(--text-primary)',
      }}>{value}</span>
    </div>
  );
}
