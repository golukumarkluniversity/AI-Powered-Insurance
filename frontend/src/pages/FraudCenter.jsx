import React, { useState, useEffect } from 'react';
import { 
  ShieldAlert, AlertTriangle, Search, RefreshCw, Eye, CheckCircle, XCircle,
  TrendingUp, Users, BarChart3, Clock, Filter, ChevronDown, ChevronUp
} from 'lucide-react';
import { 
  BarChart, Bar, PieChart as RePieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';
import toast from 'react-hot-toast';
import { getFraudStats, getAllClaims } from '../services/api';

const COLORS = ['#10b981', '#f59e0b', '#ef4444', '#3b82f6', '#8b5cf6'];

export default function FraudCenter() {
  const [fraudStats, setFraudStats] = useState(null);
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all'); // all, flagged, clean
  const [expandedClaim, setExpandedClaim] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [statsRes, claimsRes] = await Promise.all([
        getFraudStats(),
        getAllClaims(),
      ]);
      setFraudStats(statsRes.data);
      setClaims(claimsRes.data || []);
    } catch (err) {
      console.error(err);
      toast.error('Failed to load fraud data');
    }
    setLoading(false);
  };

  const flaggedClaims = claims.filter(c => c.fraud_score > 0.5 || c.status === 'fraud_flagged');
  const cleanClaims = claims.filter(c => c.fraud_score <= 0.5 && c.status !== 'fraud_flagged');

  const displayClaims = (filter === 'flagged' ? flaggedClaims : filter === 'clean' ? cleanClaims : claims)
    .filter(c => {
      if (!searchQuery) return true;
      const q = searchQuery.toLowerCase();
      return (c.worker_name?.toLowerCase().includes(q)) || 
             (c.disruption_type?.toLowerCase().includes(q)) ||
             String(c.id).includes(q);
    });

  // Fraud distribution data
  const fraudDistribution = [
    { name: 'Clean (< 30%)', value: claims.filter(c => c.fraud_score < 0.3).length },
    { name: 'Suspicious (30-50%)', value: claims.filter(c => c.fraud_score >= 0.3 && c.fraud_score < 0.5).length },
    { name: 'High Risk (50-70%)', value: claims.filter(c => c.fraud_score >= 0.5 && c.fraud_score < 0.7).length },
    { name: 'Fraud (70%+)', value: claims.filter(c => c.fraud_score >= 0.7).length },
  ].filter(d => d.value > 0);

  // Fraud by type
  const fraudByType = {};
  flaggedClaims.forEach(c => {
    const type = c.disruption_type || 'unknown';
    fraudByType[type] = (fraudByType[type] || 0) + 1;
  });
  const fraudTypeData = Object.entries(fraudByType).map(([name, value]) => ({
    name: name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()),
    value,
  }));

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <RefreshCw className="w-8 h-8 animate-spin text-primary-500" />
      </div>
    );
  }

  return (
    <div className="animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Fraud Detection Center</h1>
          <p className="text-gray-500">AI-powered anomaly detection and claim integrity monitoring</p>
        </div>
        <button onClick={loadData} className="btn-secondary flex items-center gap-2 mt-4 sm:mt-0">
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div className="card bg-gradient-to-br from-green-50 to-emerald-50 border border-green-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500 uppercase">Total Claims Analyzed</p>
              <p className="text-2xl font-bold text-green-700">{claims.length}</p>
            </div>
            <CheckCircle className="text-green-400" size={24} />
          </div>
        </div>
        <div className="card bg-gradient-to-br from-yellow-50 to-amber-50 border border-yellow-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500 uppercase">Suspicious Claims</p>
              <p className="text-2xl font-bold text-yellow-700">
                {claims.filter(c => c.fraud_score >= 0.3 && c.fraud_score < 0.7).length}
              </p>
            </div>
            <Eye className="text-yellow-400" size={24} />
          </div>
        </div>
        <div className="card bg-gradient-to-br from-red-50 to-rose-50 border border-red-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500 uppercase">Flagged as Fraud</p>
              <p className="text-2xl font-bold text-red-700">{flaggedClaims.length}</p>
            </div>
            <ShieldAlert className="text-red-400" size={24} />
          </div>
        </div>
        <div className="card bg-gradient-to-br from-blue-50 to-indigo-50 border border-blue-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500 uppercase">Detection Rate</p>
              <p className="text-2xl font-bold text-blue-700">
                {claims.length > 0 ? ((flaggedClaims.length / claims.length) * 100).toFixed(1) : 0}%
              </p>
            </div>
            <TrendingUp className="text-blue-400" size={24} />
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="card">
          <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
            <BarChart3 className="text-primary-500" size={20} /> Fraud Score Distribution
          </h3>
          {fraudDistribution.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <RePieChart>
                <Pie data={fraudDistribution} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>
                  {fraudDistribution.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
              </RePieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-48 text-gray-400">No fraud data</div>
          )}
        </div>

        <div className="card">
          <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
            <AlertTriangle className="text-red-500" size={20} /> Fraud by Disruption Type
          </h3>
          {fraudTypeData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={fraudTypeData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" tick={{ fontSize: 12 }} />
                <YAxis type="category" dataKey="name" width={120} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="value" name="Flagged Claims" fill="#ef4444" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-48 text-gray-400">No flagged claims</div>
          )}
        </div>
      </div>

      {/* Fraud Signals Legend */}
      <div className="card mb-6">
        <h3 className="font-semibold text-lg mb-3 flex items-center gap-2">
          <ShieldAlert className="text-purple-500" size={20} /> AI Fraud Signals
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {[
            { signal: 'Timing Anomaly', desc: 'Claims during unusual hours or suspicious timing patterns' },
            { signal: 'Frequency Anomaly', desc: 'Unusually high number of claims in a short period' },
            { signal: 'Location Mismatch', desc: 'No disruption events recorded in the claimed area' },
            { signal: 'Severity Inconsistency', desc: 'Claimed hours lost don\'t match the disruption severity' },
            { signal: 'Pattern Anomaly', desc: 'Claim patterns don\'t match historical worker behavior' },
            { signal: 'Duplicate Detection', desc: 'Similar claims submitted within a short timeframe' },
          ].map(({ signal, desc }) => (
            <div key={signal} className="bg-gray-50 rounded-lg p-3">
              <p className="text-sm font-medium text-gray-800">{signal}</p>
              <p className="text-xs text-gray-500 mt-1">{desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Claims Table */}
      <div className="card">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-4">
          <h3 className="font-semibold text-lg flex items-center gap-2">
            <Eye className="text-gray-500" size={20} /> All Claims Review
          </h3>
          <div className="flex gap-3 mt-3 sm:mt-0">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
              <input 
                type="text" className="input-field pl-9 py-1.5 text-sm w-48"
                placeholder="Search claims..."
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
              />
            </div>
            <div className="flex bg-gray-100 rounded-lg p-1">
              {['all', 'flagged', 'clean'].map(f => (
                <button 
                  key={f}
                  onClick={() => setFilter(f)}
                  className={`px-3 py-1 rounded-md text-xs font-medium transition-colors capitalize
                    ${filter === f ? 'bg-white shadow-sm' : ''}`}
                >{f}</button>
              ))}
            </div>
          </div>
        </div>

        <div className="space-y-2">
          {displayClaims.length > 0 ? displayClaims.slice(0, 20).map(claim => {
            const isExpanded = expandedClaim === claim.id;
            const isFlagged = claim.fraud_score > 0.5 || claim.status === 'fraud_flagged';
            
            return (
              <div 
                key={claim.id} 
                className={`p-3 rounded-lg border cursor-pointer transition-colors hover:bg-gray-50
                  ${isFlagged ? 'border-red-200 bg-red-50/50' : 'border-gray-100'}`}
                onClick={() => setExpandedClaim(isExpanded ? null : claim.id)}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center
                      ${isFlagged ? 'bg-red-100' : 'bg-green-100'}`}>
                      {isFlagged ? <AlertTriangle className="text-red-600" size={16} /> : <CheckCircle className="text-green-600" size={16} />}
                    </div>
                    <div>
                      <p className="text-sm font-medium">
                        Claim #{claim.id} {claim.worker_name && `• ${claim.worker_name}`}
                      </p>
                      <p className="text-xs text-gray-500">
                        {(claim.disruption_type || '').replace(/_/g, ' ')} • {new Date(claim.created_at).toLocaleDateString('en-IN')}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    {/* Fraud Score Bar */}
                    <div className="hidden sm:block w-24">
                      <div className="flex justify-between text-xs mb-0.5">
                        <span className="text-gray-500">Fraud</span>
                        <span className={`font-medium ${claim.fraud_score > 0.7 ? 'text-red-600' : claim.fraud_score > 0.4 ? 'text-yellow-600' : 'text-green-600'}`}>
                          {(claim.fraud_score * 100).toFixed(0)}%
                        </span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-1.5">
                        <div 
                          className={`h-1.5 rounded-full ${claim.fraud_score > 0.7 ? 'bg-red-500' : claim.fraud_score > 0.4 ? 'bg-yellow-500' : 'bg-green-500'}`}
                          style={{ width: `${Math.min(claim.fraud_score * 100, 100)}%` }}
                        ></div>
                      </div>
                    </div>
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium
                      ${claim.status === 'approved' || claim.status === 'auto_approved' ? 'bg-green-100 text-green-700'
                      : claim.status === 'fraud_flagged' ? 'bg-red-100 text-red-700'
                      : claim.status === 'pending' ? 'bg-yellow-100 text-yellow-700'
                      : 'bg-gray-100 text-gray-700'}`}>
                      {claim.status?.replace('_', ' ')}
                    </span>
                    {isExpanded ? <ChevronUp size={14} className="text-gray-400" /> : <ChevronDown size={14} className="text-gray-400" />}
                  </div>
                </div>

                {isExpanded && (
                  <div className="mt-3 pt-3 border-t border-gray-100">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                      <div>
                        <p className="text-gray-500 text-xs">Worker ID</p>
                        <p className="font-medium">#{claim.worker_id}</p>
                      </div>
                      <div>
                        <p className="text-gray-500 text-xs">Hours Lost</p>
                        <p className="font-medium">{claim.hours_lost || 'N/A'}</p>
                      </div>
                      <div>
                        <p className="text-gray-500 text-xs">Payout</p>
                        <p className="font-medium text-green-600">₹{claim.payout_amount || 0}</p>
                      </div>
                      <div>
                        <p className="text-gray-500 text-xs">Fraud Score</p>
                        <p className={`font-bold ${claim.fraud_score > 0.7 ? 'text-red-600' : claim.fraud_score > 0.4 ? 'text-yellow-600' : 'text-green-600'}`}>
                          {(claim.fraud_score * 100).toFixed(1)}%
                        </p>
                      </div>
                    </div>
                    {claim.fraud_flags && claim.fraud_flags.length > 0 && (
                      <div className="mt-3 bg-red-50 border border-red-200 rounded-lg p-3">
                        <p className="text-xs font-semibold text-red-700 mb-1">Detected Fraud Signals:</p>
                        <div className="flex flex-wrap gap-2">
                          {claim.fraud_flags.map((flag, i) => (
                            <span key={i} className="px-2 py-1 bg-red-100 text-red-700 rounded-md text-xs flex items-center gap-1">
                              <AlertTriangle size={10} /> {flag}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          }) : (
            <div className="text-center py-8 text-gray-400">
              <ShieldAlert className="w-12 h-12 mx-auto mb-3 opacity-50" />
              <p>No claims match your criteria</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
