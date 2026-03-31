import React, { useState } from 'react';
import TrustBadge from './TrustBadge';

const QUICK_AMOUNTS = [100, 500, 1000, 2000, 5000, 10000];

const DEMO_USERS = [
  { id: 'USR_0001', label: 'Rahul (Normal user)' },
  { id: 'USR_0010', label: 'Priya (Frequent sender)' },
  { id: 'USR_0042', label: 'Suspect_42 (Fraud ring)' },
  { id: 'USR_0199', label: 'Ghost_199 (Sleeper)' },
];

const DEMO_RECEIVERS = [
  { id: 'RCV_0001', label: 'merchant@paytm' },
  { id: 'RCV_0005', label: 'friend@upi' },
  { id: 'RCV_0091', label: '⚠️ flagged@suspicious' },
  { id: 'RCV_RING_0_0', label: '🔴 ring_member@upi' },
];

export default function PaymentForm({ onSubmit }) {
  const [userId, setUserId] = useState('USR_0001');
  const [receiverId, setReceiverId] = useState('RCV_0001');
  const [amount, setAmount] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!amount || parseFloat(amount) <= 0) return;

    setLoading(true);
    await onSubmit({
      user_id: userId,
      receiver_id: receiverId,
      amount: parseFloat(amount),
      device_id: 'DEV_001',
      lat: 28.6139,
      lon: 77.2090,
      tx_velocity: 1,
    });
    setLoading(false);
  };

  return (
    <form onSubmit={handleSubmit} className="fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      {/* Sender */}
      <div>
        <label style={labelStyle}>Sending from</label>
        <select
          value={userId}
          onChange={(e) => setUserId(e.target.value)}
          style={selectStyle}
        >
          {DEMO_USERS.map(u => (
            <option key={u.id} value={u.id}>{u.label}</option>
          ))}
        </select>
      </div>

      {/* Receiver */}
      <div>
        <label style={labelStyle}>Sending to (UPI ID)</label>
        <select
          value={receiverId}
          onChange={(e) => setReceiverId(e.target.value)}
          style={selectStyle}
        >
          {DEMO_RECEIVERS.map(r => (
            <option key={r.id} value={r.id}>{r.label}</option>
          ))}
        </select>
        <TrustBadge receiverId={receiverId} />
      </div>

      {/* Amount */}
      <div>
        <label style={labelStyle}>Amount (₹)</label>
        <div style={{ position: 'relative' }}>
          <span style={{
            position: 'absolute', left: 16, top: '50%', transform: 'translateY(-50%)',
            fontSize: '1.3rem', fontWeight: 700, color: 'var(--secondary)',
          }}>₹</span>
          <input
            type="number"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            placeholder="0"
            min="1"
            style={{
              ...inputStyle,
              paddingLeft: 40,
              fontSize: '1.5rem',
              fontWeight: 700,
              height: 60,
            }}
          />
        </div>
      </div>

      {/* Quick amounts */}
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        {QUICK_AMOUNTS.map(a => (
          <button
            key={a}
            type="button"
            onClick={() => setAmount(String(a))}
            style={{
              padding: '8px 14px',
              border: amount === String(a) ? '2px solid var(--primary)' : '1px solid var(--border)',
              borderRadius: 'var(--radius-full)',
              background: amount === String(a) ? 'var(--primary-light)' : 'white',
              color: amount === String(a) ? 'var(--primary)' : 'var(--text-secondary)',
              fontSize: '0.82rem',
              fontWeight: 600,
              cursor: 'pointer',
              transition: 'all 0.15s ease',
              fontFamily: 'var(--font)',
            }}
          >
            ₹{a.toLocaleString()}
          </button>
        ))}
      </div>

      {/* Preset fraud scenarios */}
      <div style={{
        padding: 12, background: '#f0f4ff', borderRadius: 'var(--radius-md)',
        border: '1px dashed #c0cfff',
      }}>
        <div style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--secondary)', marginBottom: 8 }}>
          🎮 DEMO QUICK-FILLS
        </div>
        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
          <DemoBtn label="✅ Normal" onClick={() => { setUserId('USR_0001'); setReceiverId('RCV_0001'); setAmount('500'); }} />
          <DemoBtn label="⚠️ Spike" onClick={() => { setUserId('USR_0001'); setReceiverId('RCV_0091'); setAmount('75000'); }} />
          <DemoBtn label="🔴 Ring" onClick={() => { setUserId('USR_0042'); setReceiverId('RCV_RING_0_0'); setAmount('50000'); }} />
          <DemoBtn label="👻 Sleeper" onClick={() => { setUserId('USR_0199'); setReceiverId('RCV_0091'); setAmount('45000'); }} />
        </div>
      </div>

      {/* Pay button */}
      <button
        type="submit"
        disabled={!amount || parseFloat(amount) <= 0 || loading}
        style={{
          width: '100%',
          padding: '16px',
          background: (!amount || parseFloat(amount) <= 0) ? '#ccc' : 'linear-gradient(135deg, #00BAF2, #0095c8)',
          color: 'white',
          border: 'none',
          borderRadius: 'var(--radius-lg)',
          fontSize: '1.05rem',
          fontWeight: 700,
          cursor: (!amount || parseFloat(amount) <= 0) ? 'not-allowed' : 'pointer',
          transition: 'all 0.2s ease',
          boxShadow: (!amount || parseFloat(amount) <= 0) ? 'none' : '0 4px 15px rgba(0, 186, 242, 0.3)',
          fontFamily: 'var(--font)',
          letterSpacing: '0.3px',
        }}
      >
        {loading ? 'Checking...' : `Pay ₹${amount ? parseFloat(amount).toLocaleString() : '0'}`}
      </button>

      <div style={{ textAlign: 'center', fontSize: '0.72rem', color: 'var(--text-muted)' }}>
        🔒 Protected by PayShield AI — Fraud detection in real-time
      </div>
    </form>
  );
}

function DemoBtn({ label, onClick }) {
  return (
    <button type="button" onClick={onClick} style={{
      padding: '5px 10px', borderRadius: 'var(--radius-full)',
      border: '1px solid #c0cfff', background: 'white', fontSize: '0.72rem',
      fontWeight: 600, cursor: 'pointer', fontFamily: 'var(--font)',
      color: 'var(--secondary)', transition: 'all 0.15s ease',
    }}>
      {label}
    </button>
  );
}

const labelStyle = {
  display: 'block',
  fontSize: '0.8rem',
  fontWeight: 600,
  color: 'var(--text-secondary)',
  marginBottom: 6,
  textTransform: 'uppercase',
  letterSpacing: '0.5px',
};

const selectStyle = {
  width: '100%',
  padding: '12px 16px',
  border: '1.5px solid var(--border)',
  borderRadius: 'var(--radius-md)',
  fontSize: '0.9rem',
  fontFamily: 'var(--font)',
  color: 'var(--text-primary)',
  background: 'white',
  cursor: 'pointer',
  outline: 'none',
  transition: 'border 0.2s ease',
};

const inputStyle = {
  width: '100%',
  padding: '12px 16px',
  border: '1.5px solid var(--border)',
  borderRadius: 'var(--radius-md)',
  fontSize: '0.95rem',
  fontFamily: 'var(--font)',
  color: 'var(--text-primary)',
  outline: 'none',
  transition: 'border 0.2s ease',
};
