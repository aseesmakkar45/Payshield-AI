import React, { useState, useEffect, useCallback } from 'react';
import { getRecentTransactions, triggerScenario, getGraphData, healthCheck } from '../api/api';
import LiveFeed from '../components/LiveFeed';
import RiskTable from '../components/RiskTable';
import GraphView from '../components/GraphView';
import RiskBreakdown from '../components/RiskBreakdown';
import ScenarioPanel from '../components/ScenarioPanel';

export default function AnalystDashboard() {
  const [transactions, setTransactions] = useState([]);
  const [selectedTxn, setSelectedTxn] = useState(null);
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] });
  const [stats, setStats] = useState({ total: 0, low: 0, medium: 0, high: 0 });
  const [loading, setLoading] = useState(true);

  const fetchData = useCallback(async () => {
    try {
      const [txnRes, graphRes] = await Promise.all([
        getRecentTransactions(100),
        getGraphData(),
      ]);

      const txns = txnRes.data.transactions || [];
      setTransactions(txns);
      setGraphData(graphRes.data);

      // Compute stats
      const s = { total: txns.length, low: 0, medium: 0, high: 0 };
      txns.forEach(t => {
        if (t.risk_level === 'LOW') s.low++;
        else if (t.risk_level === 'MEDIUM') s.medium++;
        else s.high++;
      });
      setStats(s);
      setLoading(false);
    } catch (err) {
      console.error('Failed to fetch data:', err);
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, [fetchData]);

  const handleScenario = async (scenario) => {
    try {
      await triggerScenario(scenario);
      setTimeout(fetchData, 500);
    } catch (err) {
      console.error('Scenario trigger failed:', err);
    }
  };

  const avgLatency = transactions.length > 0
    ? (transactions.reduce((sum, t) => sum + (t.latency_ms || 0), 0) / transactions.length).toFixed(1)
    : '0';

  return (
    <div className="dashboard-container">
      {/* Header */}
      <div className="dashboard-header">
        <h1>🛡️ Fraud Intelligence Dashboard</h1>
        <p>Real-time transaction monitoring and fraud analytics</p>
      </div>

      {/* Stats */}
      <div className="stats-row">
        <div className="stat-card">
          <div className="stat-value">{stats.total}</div>
          <div className="stat-label">Total Transactions</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ color: 'var(--risk-low)' }}>{stats.low}</div>
          <div className="stat-label">Low Risk</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ color: 'var(--risk-high)' }}>{stats.medium + stats.high}</div>
          <div className="stat-label">Flagged</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ color: 'var(--primary)' }}>{avgLatency}ms</div>
          <div className="stat-label">Avg Latency</div>
        </div>
      </div>

      {/* Scenario Panel */}
      <ScenarioPanel onTrigger={handleScenario} />

      {/* Grid */}
      <div className="dashboard-grid">
        {/* Live Feed */}
        <div className="dashboard-card">
          <div className="card-header">
            <div className="card-title">
              <span style={{ color: 'var(--risk-high)', animation: 'pulse 2s infinite' }}>●</span>
              Live Transaction Feed
            </div>
            <div className="card-badge">{transactions.length} txns</div>
          </div>
          <LiveFeed transactions={transactions} onSelect={setSelectedTxn} />
        </div>

        {/* Risk Breakdown */}
        <div className="dashboard-card">
          <div className="card-header">
            <div className="card-title">📊 Risk Breakdown</div>
          </div>
          <RiskBreakdown transaction={selectedTxn || transactions[transactions.length - 1]} />
        </div>

        {/* Graph */}
        <div className="dashboard-card full-width">
          <div className="card-header">
            <div className="card-title">🕸️ Transaction Network Graph</div>
            <div className="card-badge">{graphData.nodes?.length || 0} nodes</div>
          </div>
          <GraphView data={graphData} />
        </div>

        {/* Risk Table */}
        <div className="dashboard-card full-width">
          <div className="card-header">
            <div className="card-title">📋 Risk Score Table</div>
          </div>
          <RiskTable transactions={transactions} onSelect={setSelectedTxn} />
        </div>
      </div>
    </div>
  );
}
