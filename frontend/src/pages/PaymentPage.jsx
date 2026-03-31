import React, { useState } from 'react';
import PaymentForm from '../components/PaymentForm';
import LoadingCheck from '../components/LoadingCheck';
import RiskPopup from '../components/RiskPopup';
import ConfirmationScreen from '../components/ConfirmationScreen';
import { getRiskScore, initiatePayment } from '../api/api';

const STATES = {
  FORM: 'form',
  LOADING: 'loading',
  RISK_CHECK: 'risk_check',
  CONFIRMING: 'confirming',
  RESULT: 'result',
};

export default function PaymentPage() {
  const [state, setState] = useState(STATES.FORM);
  const [paymentData, setPaymentData] = useState(null);
  const [riskResult, setRiskResult] = useState(null);
  const [paymentResult, setPaymentResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmitPayment = async (formData) => {
    setPaymentData(formData);
    setState(STATES.LOADING);
    setError(null);

    try {
      const res = await getRiskScore(formData);
      setRiskResult(res.data);

      if (res.data.risk_level === 'LOW') {
        // Silent pass — go directly to payment
        await processPayment(formData);
      } else {
        // Show risk popup for MEDIUM/HIGH/CRITICAL
        setState(STATES.RISK_CHECK);
      }
    } catch (err) {
      setError('Failed to assess risk. Please try again.');
      setState(STATES.FORM);
    }
  };

  const processPayment = async (data) => {
    setState(STATES.CONFIRMING);
    try {
      const res = await initiatePayment(data || paymentData);
      setPaymentResult(res.data);
      setRiskResult(res.data);
      setState(STATES.RESULT);
    } catch (err) {
      setError('Payment failed. Please try again.');
      setState(STATES.FORM);
    }
  };

  const handleProceed = () => {
    processPayment(paymentData);
  };

  const handleCancel = () => {
    setState(STATES.FORM);
    setRiskResult(null);
    setPaymentResult(null);
  };

  const handleNewPayment = () => {
    setState(STATES.FORM);
    setPaymentData(null);
    setRiskResult(null);
    setPaymentResult(null);
    setError(null);
  };

  return (
    <div className="mobile-frame">
      {/* Header */}
      <div style={{
        background: 'linear-gradient(135deg, #00BAF2, #002970)',
        padding: '20px 20px 24px',
        color: 'white',
      }}>
        <div style={{ fontSize: '0.8rem', opacity: 0.8, marginBottom: 4 }}>Secure UPI Payment</div>
        <div style={{ fontSize: '1.3rem', fontWeight: 700, letterSpacing: '-0.5px' }}>Send Money</div>
      </div>

      {/* Content */}
      <div style={{ padding: '20px', flex: 1 }}>
        {error && (
          <div style={{
            padding: '12px 16px',
            background: 'var(--risk-high-bg)',
            color: 'var(--risk-high)',
            borderRadius: 'var(--radius-md)',
            fontSize: '0.85rem',
            marginBottom: 16,
            animation: 'fadeIn 0.3s ease',
          }}>
            {error}
          </div>
        )}

        {state === STATES.FORM && (
          <PaymentForm onSubmit={handleSubmitPayment} />
        )}

        {state === STATES.LOADING && (
          <LoadingCheck />
        )}

        {state === STATES.RISK_CHECK && riskResult && (
          <RiskPopup
            riskResult={riskResult}
            paymentData={paymentData}
            onProceed={handleProceed}
            onCancel={handleCancel}
          />
        )}

        {state === STATES.CONFIRMING && (
          <LoadingCheck message="Processing payment..." />
        )}

        {state === STATES.RESULT && (
          <ConfirmationScreen
            paymentResult={paymentResult}
            paymentData={paymentData}
            onNewPayment={handleNewPayment}
          />
        )}
      </div>
    </div>
  );
}
