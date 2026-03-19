import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, Zap, CloudRain, TrendingUp, ChevronRight, Cpu, IndianRupee, Users } from 'lucide-react';
import toast from 'react-hot-toast';
import { loginWorker } from '../services/api';

export default function LandingPage({ onLogin }) {
  const navigate = useNavigate();
  const [showLogin, setShowLogin] = useState(false);
  const [phone, setPhone] = useState('9876543210');
  const [password, setPassword] = useState('demo123');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await loginWorker({ phone, password });
      onLogin(res.data.worker, res.data.access_token);
      toast.success(`Welcome back, ${res.data.worker.full_name}!`);
      navigate('/');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Login failed');
    }
    setLoading(false);
  };

  const features = [
    {
      icon: <Cpu className="w-6 h-6" />,
      title: "AI Risk Assessment",
      desc: "Dynamic premium calculation using ML-powered risk profiling for each worker's city, platform, and work pattern."
    },
    {
      icon: <CloudRain className="w-6 h-6" />,
      title: "Parametric Triggers",
      desc: "Automatic claim initiation when extreme weather, pollution, or social disruptions are detected in your area."
    },
    {
      icon: <Zap className="w-6 h-6" />,
      title: "Instant Payouts",
      desc: "Automated payout processing via UPI within minutes of claim approval. No paperwork needed."
    },
    {
      icon: <Shield className="w-6 h-6" />,
      title: "Fraud Detection",
      desc: "Intelligent anomaly detection protects the ecosystem while ensuring genuine claims are processed fast."
    },
  ];

  const disruptions = [
    "Extreme Heat (42°C+)", "Heavy Rain & Floods", "Severe Pollution (AQI 300+)",
    "Cyclones & Storms", "Dense Fog", "Curfews & Strikes", "Zone Closures"
  ];

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
              <Zap className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="font-bold text-xl">GigShield</h1>
              <p className="text-xs text-gray-500">AI-Powered Insurance</p>
            </div>
          </div>
          <div className="flex gap-3">
            <button onClick={() => setShowLogin(true)} className="btn-secondary text-sm">
              Log In
            </button>
            <button onClick={() => navigate('/onboard')} className="btn-primary text-sm">
              Get Covered
            </button>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="gradient-bg text-white py-20">
        <div className="max-w-7xl mx-auto px-6">
          <div className="max-w-3xl">
            <div className="badge bg-white/20 text-white mb-4">
              <IndianRupee className="w-3 h-3 mr-1" /> Weekly plans from ₹29
            </div>
            <h1 className="text-5xl font-extrabold leading-tight mb-6">
              Income Protection for<br />
              India's Gig Workers
            </h1>
            <p className="text-xl text-blue-100 mb-8 leading-relaxed">
              AI-powered parametric insurance that automatically detects disruptions 
              and pays you when extreme weather, pollution, or social events stop you 
              from working. No claims to file. No waiting.
            </p>
            <div className="flex gap-4">
              <button onClick={() => navigate('/onboard')} className="bg-white text-primary-700 px-8 py-3 rounded-lg font-semibold hover:bg-blue-50 transition-colors flex items-center gap-2">
                Start Protection <ChevronRight size={20} />
              </button>
              <button onClick={() => setShowLogin(true)} className="border-2 border-white/30 text-white px-8 py-3 rounded-lg font-medium hover:bg-white/10 transition-colors">
                Demo Login
              </button>
            </div>
            <div className="mt-6 flex items-center gap-6 text-sm text-blue-200">
              <span className="flex items-center gap-1"><Users size={16} /> 20+ Demo Workers</span>
              <span>•</span>
              <span>15 Cities Covered</span>
              <span>•</span>
              <span>10 Platforms Supported</span>
            </div>
          </div>
        </div>
      </section>

      {/* Coverage */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-center mb-3">What We Cover</h2>
          <p className="text-gray-600 text-center mb-10">Income loss from external disruptions — not health, accidents, or vehicle repairs</p>
          <div className="flex flex-wrap justify-center gap-3">
            {disruptions.map((d) => (
              <span key={d} className="bg-white border border-gray-200 px-4 py-2 rounded-full text-sm font-medium text-gray-700 shadow-sm">
                {d}
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-center mb-3">Powered by AI</h2>
          <p className="text-gray-600 text-center mb-12">Smart technology that works for gig workers</p>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((f, i) => (
              <div key={i} className="card-hover text-center">
                <div className="w-12 h-12 rounded-xl bg-primary-50 flex items-center justify-center mx-auto mb-4 text-primary-600">
                  {f.icon}
                </div>
                <h3 className="font-semibold text-lg mb-2">{f.title}</h3>
                <p className="text-gray-600 text-sm leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-center mb-12">How It Works</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            {[
              { step: "1", title: "Quick Onboard", desc: "Sign up with your platform details. Takes 2 minutes." },
              { step: "2", title: "AI Risk Profile", desc: "We analyze your city, platform, and work patterns." },
              { step: "3", title: "Weekly Coverage", desc: "Pay ₹29-149/week for automatic income protection." },
              { step: "4", title: "Auto Payouts", desc: "When disruptions hit, you get paid instantly via UPI." },
            ].map((item, i) => (
              <div key={i} className="text-center">
                <div className="w-14 h-14 rounded-full gradient-bg text-white flex items-center justify-center mx-auto mb-4 text-xl font-bold">
                  {item.step}
                </div>
                <h3 className="font-semibold text-lg mb-2">{item.title}</h3>
                <p className="text-gray-600 text-sm">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section className="py-20">
        <div className="max-w-4xl mx-auto px-6 text-center">
          <h2 className="text-3xl font-bold mb-3">Simple Weekly Pricing</h2>
          <p className="text-gray-600 mb-10">Aligned with your gig payout cycle</p>
          <div className="card border-2 border-primary-200 max-w-md mx-auto">
            <div className="badge-info mx-auto mb-4 w-fit">Most Popular</div>
            <h3 className="text-4xl font-extrabold text-primary-700 mb-2">
              ₹29 - ₹149<span className="text-lg text-gray-500 font-normal">/week</span>
            </h3>
            <p className="text-gray-600 mb-6">AI-personalized premium based on your risk profile</p>
            <ul className="text-left space-y-3 mb-8">
              {[
                "All weather disruptions covered",
                "Social disruptions (curfew, strikes) included",
                "Up to ₹2,500 weekly payout",
                "Automatic claim detection",
                "Instant UPI payouts",
                "AI fraud protection",
                "Auto-renewal option"
              ].map((item, i) => (
                <li key={i} className="flex items-center gap-2 text-sm">
                  <div className="w-5 h-5 rounded-full bg-accent-100 flex items-center justify-center flex-shrink-0">
                    <ChevronRight size={12} className="text-accent-600" />
                  </div>
                  {item}
                </li>
              ))}
            </ul>
            <button onClick={() => navigate('/onboard')} className="btn-primary w-full py-3">
              Get Started Now
            </button>
          </div>
        </div>
      </section>

      {/* Login Modal */}
      {showLogin && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setShowLogin(false)}>
          <div className="bg-white rounded-2xl p-8 w-full max-w-md shadow-2xl" onClick={e => e.stopPropagation()}>
            <h2 className="text-2xl font-bold mb-2">Welcome Back</h2>
            <p className="text-gray-500 text-sm mb-6">Demo credentials pre-filled for you</p>
            <form onSubmit={handleLogin}>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Phone Number</label>
                  <input
                    type="text"
                    className="input-field"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="10-digit phone number"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
                  <input
                    type="password"
                    className="input-field"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Password"
                  />
                </div>
                <button type="submit" className="btn-primary w-full py-3" disabled={loading}>
                  {loading ? 'Logging in...' : 'Log In'}
                </button>
              </div>
            </form>
            <p className="text-xs text-gray-500 mt-4 text-center">
              Demo: Phone <b>9876543210</b> | Password <b>demo123</b>
            </p>
          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-12">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <div className="flex items-center justify-center gap-3 mb-4">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
              <Zap className="w-4 h-4 text-white" />
            </div>
            <span className="font-bold text-white text-lg">GigShield</span>
          </div>
          <p className="text-sm mb-2">AI-Powered Parametric Insurance for India's Gig Economy</p>
          <p className="text-xs">Protecting delivery partners across 15 cities | 10 platforms supported</p>
          <p className="text-xs mt-4 text-gray-600">Hackathon Demo — Not actual insurance</p>
        </div>
      </footer>
    </div>
  );
}
