import React, { useState, useEffect } from 'react';
import { getReceiverRisk } from '../api/api';

export default function TrustBadge({ receiverId }) {
  const [trust, setTrust] = useState(null);

  useEffect(() => {
    if (!receiverId) return;
    getReceiverRisk(receiverId)
      .then(res => setTrust(res.data))
      .catch(() => setTrust(null));
  }, [receiverId]);

  if (!trust) return null;

  const score = trust.trust_score;
  const isTrusted = score > 0.7;
  const isSuspicious = score < 0.4;

  const color = isSuspicious ? 'var(--risk-high)' : isTrusted ? 'var(--risk-low)' : 'var(--risk-medium)';
  const bg = isSuspicious ? 'var(--risk-high-bg)' : isTrusted ? 'var(--risk-low-bg)' : 'var(--risk-medium-bg)';
  const icon = isSuspicious ? '⚠️' : isTrusted ? '✅' : '🔶';
  const label = isSuspicious ? 'Low Trust' : isTrusted ? 'Trusted' : 'Unverified';

  return (
    <div style={{
      display: 'inline-flex', alignItems: 'center', gap: 6,
      padding: '4px 10px', borderRadius: 'var(--radius-full)',
      background: bg, color: color,
      fontSize: '0.72rem', fontWeight: 600, marginTop: 6,
    }}>
      {icon} {label} • Score: {(score * 100).toFixed(0)}%
    </div>
  );
}
