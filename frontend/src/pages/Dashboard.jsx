import React, { useState, useEffect } from 'react';
import { 
  Shield, AlertTriangle, CloudRain, TrendingUp, IndianRupee, 
  Clock, CheckCircle, XCircle, BarChart3, Zap, RefreshCw,
  ThermometerSun, Wind, Droplets, Eye
} from 'lucide-react';
import toast from 'react-hot-toast';
import { getDashboard, getWeather, getWorkerPolicies, getWorkerClaims, checkTriggers } from '../services/api';

export default function Dashboard({ worker }) {
  const [stats, setStats] = useState(null);
  const [weather, setWeather] = useState(null);
  const [policies, setPolicies] = useState([]);
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [triggerLoading, setTriggerLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [dashRes, weatherRes, policiesRes, claimsRes] = await Promise.all([
        getDashboard(),
        getWeather(worker.city),
        getWorkerPolicies(worker.id),
        getWorkerClaims(worker.id),
      ]);
      setStats(dashRes.data);
      setWeather(weatherRes.data);
      setPolicies(policiesRes.data);
      setClaims(claimsRes.data);
    } catch (err) {
      console.error(err);
      toast.error('Failed to load dashboard');
    }
    setLoading(false);
  };

  const handleCheckTriggers = async () => {
    setTriggerLoading(true);
    try {
      const res = await checkTriggers();
      if (res.data.events_detected > 0) {
        toast.success(`${res.data.events_detected} disruption event(s) detected! Auto-claims created.`);
      } else {
        toast.success('No disruptions detected. All clear!');
      }
      loadData();
    } catch (err) {
      toast.error('Trigger check failed');
    }
    setTriggerLoading(false);
  };

  const activePolicies = policies.filter(p => p.status === 'active');
  const recentClaims = claims.slice(0, 5);

  const getStatusBadge = (status) => {
    const styles = {
      approved: 'badge-success', pending: 'badge-warning',
      rejected: 'badge-danger', active: 'badge-success',
      expired: 'badge-danger', auto_approved: 'badge-success',
    };
    return styles[status] || 'badge-info';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <RefreshCw className="w-8 h-8 animate-spin text-primary-500 mx-auto mb-3" />
          <p className="text-gray-500">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="animate-fade-in">
      {/* Welcome Header */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Welcome back, {worker.full_name.split(' ')[0]}!</h1>
          <p className="text-gray-500 mt-1">{worker.platform} • {worker.city} • {worker.vehicle_type.replace('_', ' ')}</p>
        </div>
        <div className="flex gap-3 mt-4 lg:mt-0">
          <button onClick={handleCheckTriggers} className="btn-primary flex items-center gap-2" disabled={triggerLoading}>
            {triggerLoading ? <RefreshCw size={16} className="animate-spin" /> : <Zap size={16} />}
            Check Triggers
          </button>
          <button onClick={loadData} className="btn-secondary flex items-center gap-2">
            <RefreshCw size={16} /> Refresh
          </button>
        </div>
      </div>

      {/* Stats Overview */}
      {stats && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <div className="card bg-gradient-to-br from-primary-50 to-blue-50 border border-primary-100">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-primary-500 flex items-center justify-center">
                <Shield className="w-5 h-5 text-white" />
              </div>
              <div>
                <p className="text-xs text-gray-500 uppercase tracking-wide">Active Policies</p>
                <p className="text-2xl font-bold text-primary-700">{stats.active_policies}</p>
              </div>
            </div>
          </div>
          <div className="card bg-gradient-to-br from-accent-50 to-green-50 border border-accent-100">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-accent-500 flex items-center justify-center">
                <IndianRupee className="w-5 h-5 text-white" />
              </div>
              <div>
                <p className="text-xs text-gray-500 uppercase tracking-wide">Total Payouts</p>
                <p className="text-2xl font-bold text-accent-700">₹{(stats.total_payouts || 0).toLocaleString('en-IN')}</p>
              </div>
            </div>
          </div>
          <div className="card bg-gradient-to-br from-yellow-50 to-orange-50 border border-yellow-100">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-yellow-500 flex items-center justify-center">
                <AlertTriangle className="w-5 h-5 text-white" />
              </div>
              <div>
                <p className="text-xs text-gray-500 uppercase tracking-wide">Total Claims</p>
                <p className="text-2xl font-bold text-yellow-700">{stats.total_claims}</p>
              </div>
            </div>
          </div>
          <div className="card bg-gradient-to-br from-purple-50 to-pink-50 border border-purple-100">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-purple-500 flex items-center justify-center">
                <BarChart3 className="w-5 h-5 text-white" />
              </div>
              <div>
                <p className="text-xs text-gray-500 uppercase tracking-wide">Risk Score</p>
                <p className="text-2xl font-bold text-purple-700">{(worker.risk_score * 100).toFixed(0)}%</p>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column */}
        <div className="lg:col-span-2 space-y-6">
          {/* Active Policy Card */}
          {activePolicies.length > 0 ? (
            <div className="card border-2 border-primary-200">
              <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
                <Shield className="text-primary-600" size={20} /> Active Coverage
              </h3>
              {activePolicies.map(policy => (
                <div key={policy.id} className="bg-primary-50 rounded-lg p-4 mb-3">
                  <div className="flex justify-between items-start mb-3">
                    <div>
                      <span className="badge-success text-xs">Active</span>
                      <p className="text-sm text-gray-600 mt-1">Policy #{policy.id}</p>
                    </div>
                    <div className="text-right">
                      <p className="text-xl font-bold text-primary-700">₹{policy.weekly_premium}/week</p>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <span className="text-gray-500">Coverage</span>
                      <p className="font-medium">{policy.coverage_type || 'comprehensive'}</p>
                    </div>
                    <div>
                      <span className="text-gray-500">Max Payout</span>
                      <p className="font-medium">₹{policy.max_weekly_payout}/week</p>
                    </div>
                    <div>
                      <span className="text-gray-500">Valid From</span>
                      <p className="font-medium">{new Date(policy.start_date).toLocaleDateString('en-IN')}</p>
                    </div>
                    <div>
                      <span className="text-gray-500">Valid Until</span>
                      <p className="font-medium">{new Date(policy.end_date).toLocaleDateString('en-IN')}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="card border-2 border-dashed border-gray-300 text-center py-10">
              <Shield className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <h3 className="text-lg font-semibold text-gray-700 mb-2">No Active Policy</h3>
              <p className="text-gray-500 text-sm mb-4">Get protected from income disruptions starting at ₹29/week</p>
              <a href="/policies" className="btn-primary inline-flex">Get Covered</a>
            </div>
          )}

          {/* Recent Claims */}
          <div className="card">
            <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
              <Clock className="text-gray-500" size={20} /> Recent Claims
            </h3>
            {recentClaims.length > 0 ? (
              <div className="space-y-3">
                {recentClaims.map(claim => (
                  <div key={claim.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <div className={`w-8 h-8 rounded-lg flex items-center justify-center
                        ${claim.status === 'approved' || claim.status === 'auto_approved' ? 'bg-green-100 text-green-600' 
                        : claim.status === 'pending' ? 'bg-yellow-100 text-yellow-600' 
                        : 'bg-red-100 text-red-600'}`}>
                        {claim.status === 'approved' || claim.status === 'auto_approved' ? <CheckCircle size={16} /> 
                        : claim.status === 'pending' ? <Clock size={16} /> 
                        : <XCircle size={16} />}
                      </div>
                      <div>
                        <p className="text-sm font-medium">{claim.disruption_type?.replace('_', ' ') || 'Disruption'}</p>
                        <p className="text-xs text-gray-500">{new Date(claim.created_at).toLocaleDateString('en-IN')}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className={getStatusBadge(claim.status)}>{claim.status}</span>
                      {claim.payout_amount > 0 && (
                        <p className="text-sm font-semibold text-green-600 mt-1">₹{claim.payout_amount}</p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-sm text-center py-6">No claims yet. Your coverage is active!</p>
            )}
          </div>
        </div>

        {/* Right Column - Weather */}
        <div className="space-y-6">
          {weather && (
            <div className="card">
              <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
                <CloudRain className="text-blue-500" size={20} /> Weather - {worker.city}
              </h3>
              <div className="space-y-3">
                <div className="flex items-center justify-between p-3 bg-orange-50 rounded-lg">
                  <div className="flex items-center gap-2">
                    <ThermometerSun className="text-orange-500" size={18} />
                    <span className="text-sm">Temperature</span>
                  </div>
                  <span className="font-bold text-orange-700">{weather.temperature}°C</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
                  <div className="flex items-center gap-2">
                    <Droplets className="text-blue-500" size={18} />
                    <span className="text-sm">Humidity</span>
                  </div>
                  <span className="font-bold text-blue-700">{weather.humidity}%</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex items-center gap-2">
                    <Wind className="text-gray-500" size={18} />
                    <span className="text-sm">Wind Speed</span>
                  </div>
                  <span className="font-bold text-gray-700">{weather.wind_speed} km/h</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-purple-50 rounded-lg">
                  <div className="flex items-center gap-2">
                    <Eye className="text-purple-500" size={18} />
                    <span className="text-sm">AQI</span>
                  </div>
                  <span className={`font-bold ${weather.aqi > 200 ? 'text-red-600' : weather.aqi > 100 ? 'text-yellow-600' : 'text-green-600'}`}>
                    {weather.aqi}
                  </span>
                </div>
                <div className="flex items-center justify-between p-3 bg-cyan-50 rounded-lg">
                  <div className="flex items-center gap-2">
                    <CloudRain className="text-cyan-500" size={18} />
                    <span className="text-sm">Rainfall</span>
                  </div>
                  <span className="font-bold text-cyan-700">{weather.rainfall} mm/hr</span>
                </div>
              </div>
              {weather.alerts && weather.alerts.length > 0 && (
                <div className="mt-4 bg-red-50 border border-red-200 rounded-lg p-3">
                  <p className="text-sm font-semibold text-red-700 flex items-center gap-2">
                    <AlertTriangle size={16} /> Weather Alert
                  </p>
                  {weather.alerts.map((alert, i) => (
                    <p key={i} className="text-xs text-red-600 mt-1">{alert}</p>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Risk Profile */}
          <div className="card">
            <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
              <TrendingUp className="text-purple-500" size={20} /> Risk Profile
            </h3>
            <div className="mb-4">
              <div className="flex justify-between text-sm mb-1">
                <span className="text-gray-500">Risk Score</span>
                <span className="font-semibold">{(worker.risk_score * 100).toFixed(0)}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div 
                  className={`h-3 rounded-full ${
                    worker.risk_score < 0.3 ? 'bg-green-500' 
                    : worker.risk_score < 0.6 ? 'bg-yellow-500' 
                    : 'bg-red-500'
                  }`}
                  style={{ width: `${worker.risk_score * 100}%` }}
                ></div>
              </div>
              <p className="text-xs text-gray-500 mt-1">
                {worker.risk_score < 0.3 ? 'Low risk — Lower premiums!' 
                : worker.risk_score < 0.6 ? 'Moderate risk' 
                : 'High risk — Your area has frequent disruptions'}
              </p>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-500">Risk Level</span>
                <span className={`font-medium ${
                  worker.risk_level === 'low' ? 'text-green-600' 
                  : worker.risk_level === 'medium' ? 'text-yellow-600' 
                  : 'text-red-600'
                }`}>{worker.risk_level || 'Assessed'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Coverage Status</span>
                <span className="font-medium text-green-600">{activePolicies.length > 0 ? 'Protected' : 'Unprotected'}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
