import React from 'react';

export default function LoadingCheck({ message = 'Securing your payment...' }) {
  return (
    <div className="fade-in" style={{
      display: 'flex', flexDirection: 'column', alignItems: 'center',
      justifyContent: 'center', padding: '60px 20px', textAlign: 'center',
    }}>
      {/* Animated shield */}
      <div style={{
        width: 80, height: 80, borderRadius: '50%',
        background: 'linear-gradient(135deg, #e0f4fd, #cce5ff)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        marginBottom: 24, position: 'relative',
      }}>
        <div style={{
          position: 'absolute', inset: -4,
          border: '3px solid transparent',
          borderTopColor: 'var(--primary)',
          borderRadius: '50%',
          animation: 'spin 1s linear infinite',
        }} />
        <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="var(--primary)" strokeWidth="2">
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
        </svg>
      </div>

      {/* Scan lines */}
      <div style={{
        width: '100%', maxWidth: 240, height: 4, background: '#eee',
        borderRadius: 2, overflow: 'hidden', marginBottom: 16,
      }}>
        <div style={{
          width: '40%', height: '100%',
          background: 'linear-gradient(90deg, transparent, var(--primary), transparent)',
          animation: 'shimmer 1.5s ease-in-out infinite',
          backgroundSize: '200% 100%',
        }} />
      </div>

      <div style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: 6 }}>
        {message}
      </div>
      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
        Running AI fraud analysis in real-time
      </div>

      {/* Micro-steps */}
      <div style={{
        marginTop: 24, display: 'flex', flexDirection: 'column', gap: 8,
        width: '100%', maxWidth: 260,
      }}>
        {['ML Pattern Analysis', 'Behavioral Check', 'Graph Intelligence', 'Rule Verification'].map((step, i) => (
          <div key={step} style={{
            display: 'flex', alignItems: 'center', gap: 10,
            fontSize: '0.78rem', color: 'var(--text-secondary)',
            animation: `fadeIn ${0.3 + i * 0.2}s ease-out`,
          }}>
            <div style={{
              width: 16, height: 16, borderRadius: '50%',
              border: '2px solid var(--primary)',
              animation: 'pulse 1s ease-in-out infinite',
              animationDelay: `${i * 0.2}s`,
            }} />
            {step}
          </div>
        ))}
      </div>
    </div>
  );
}
