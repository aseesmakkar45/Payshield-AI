import React from 'react'
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom'
import PaymentPage from './pages/PaymentPage'
import AnalystDashboard from './pages/AnalystDashboard'
import './App.css'

function NavBar() {
  const location = useLocation();
  return (
    <nav className="app-nav">
      <div className="nav-brand">
        <div className="nav-logo">
          <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
            <rect width="28" height="28" rx="8" fill="url(#grad1)"/>
            <path d="M8 14L12 18L20 10" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
            <defs><linearGradient id="grad1" x1="0" y1="0" x2="28" y2="28"><stop stopColor="#00BAF2"/><stop offset="1" stopColor="#002970"/></linearGradient></defs>
          </svg>
        </div>
        <span className="nav-title">PayShield<span className="nav-ai">AI</span></span>
      </div>
      <div className="nav-links">
        <Link to="/" className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/></svg>
          Payment
        </Link>
        <Link to="/dashboard" className={`nav-link ${location.pathname === '/dashboard' ? 'active' : ''}`}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/></svg>
          Dashboard
        </Link>
      </div>
    </nav>
  );
}

function App() {
  return (
    <Router>
      <div className="app-container">
        <NavBar />
        <main className="app-main">
          <Routes>
            <Route path="/" element={<PaymentPage />} />
            <Route path="/dashboard" element={<AnalystDashboard />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
