import React, { useState, useEffect } from 'react';
import { 
  FileText, Plus, RefreshCw, IndianRupee, Clock, CheckCircle, XCircle,
  AlertTriangle, CloudRain, ThermometerSun, Wind, Shield, Filter, Eye
} from 'lucide-react';
import toast from 'react-hot-toast';
import { getWorkerClaims, submitClaim, getWorkerPolicies } from '../services/api';

const DISRUPTION_TYPES = [
  { value: 'extreme_heat', label: 'Extreme Heat (42°C+)', icon: <ThermometerSun size={16} /> },
  { value: 'heavy_rain', label: 'Heavy Rain / Floods', icon: <CloudRain size={16} /> },
  { value: 'severe_pollution', label: 'Severe Pollution (AQI 300+)', icon: <Wind size={16} /> },
  { value: 'cyclone', label: 'Cyclone / Storm', icon: <AlertTriangle size={16} /> },
  { value: 'dense_fog', label: 'Dense Fog', icon: <Eye size={16} /> },
  { value: 'social_unrest', label: 'Curfew / Strike / Protest', icon: <Shield size={16} /> },
  { value: 'infrastructure', label: 'Zone Closure / Road Block', icon: <AlertTriangle size={16} /> },
];

export default function ClaimsPage({ worker }) {
  const [claims, setClaims] = useState([]);
  const [policies, setPolicies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showSubmit, setShowSubmit] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [filter, setFilter] = useState('all');
  const [selectedClaim, setSelectedClaim] = useState(null);

  const [claimForm, setClaimForm] = useState({
    disruption_type: 'extreme_heat',
    description: '',
    hours_lost: 4,
    evidence_url: '',
  });

  useEffect(() => {
    loadData();
  }, [worker.id]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [claimsRes, policiesRes] = await Promise.all([
        getWorkerClaims(worker.id),
        getWorkerPolicies(worker.id),
      ]);
      setClaims(claimsRes.data);
      setPolicies(policiesRes.data);
    } catch {
      toast.error('Failed to load claims');
    }
    setLoading(false);
  };

  const handleSubmitClaim = async () => {
    const activePolicy = policies.find(p => p.status === 'active');
    if (!activePolicy) {
      toast.error('You need an active policy to submit a claim');
      return;
    }

    setSubmitting(true);
    try {
      await submitClaim({
        worker_id: worker.id,
        policy_id: activePolicy.id,
        disruption_type: claimForm.disruption_type,
        description: claimForm.description,
        hours_lost: claimForm.hours_lost,
        evidence_url: claimForm.evidence_url,
      });
      toast.success('Claim submitted! It will be processed by our AI system.');
      setShowSubmit(false);
      setClaimForm({ disruption_type: 'extreme_heat', description: '', hours_lost: 4, evidence_url: '' });
      loadData();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Claim submission failed');
    }
    setSubmitting(false);
  };

  const filteredClaims = filter === 'all' ? claims : claims.filter(c => c.status === filter);

  const statusConfig = {
    pending: { bg: 'bg-yellow-100', text: 'text-yellow-700', icon: <Clock size={14} /> },
    approved: { bg: 'bg-green-100', text: 'text-green-700', icon: <CheckCircle size={14} /> },
    auto_approved: { bg: 'bg-green-100', text: 'text-green-700', icon: <CheckCircle size={14} /> },
    rejected: { bg: 'bg-red-100', text: 'text-red-700', icon: <XCircle size={14} /> },
    fraud_flagged: { bg: 'bg-red-100', text: 'text-red-700', icon: <AlertTriangle size={14} /> },
    processing: { bg: 'bg-blue-100', text: 'text-blue-700', icon: <RefreshCw size={14} /> },
  };

  const totalPaid = claims.filter(c => c.payout_amount > 0).reduce((sum, c) => sum + c.payout_amount, 0);
  const approvedCount = claims.filter(c => c.status === 'approved' || c.status === 'auto_approved').length;
  const pendingCount = claims.filter(c => c.status === 'pending').length;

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
          <h1 className="text-2xl font-bold">Claims</h1>
          <p className="text-gray-500">Track and submit disruption claims</p>
        </div>
        <button 
          onClick={() => setShowSubmit(!showSubmit)} 
          className="btn-primary flex items-center gap-2 mt-4 sm:mt-0"
        >
          <Plus size={16} /> Submit Claim
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 mb-6">
        <div className="card bg-blue-50 border border-blue-100 py-3">
          <p className="text-xs text-gray-500 uppercase">Total Claims</p>
          <p className="text-2xl font-bold text-blue-700">{claims.length}</p>
        </div>
        <div className="card bg-green-50 border border-green-100 py-3">
          <p className="text-xs text-gray-500 uppercase">Approved</p>
          <p className="text-2xl font-bold text-green-700">{approvedCount}</p>
        </div>
        <div className="card bg-yellow-50 border border-yellow-100 py-3">
          <p className="text-xs text-gray-500 uppercase">Pending</p>
          <p className="text-2xl font-bold text-yellow-700">{pendingCount}</p>
        </div>
        <div className="card bg-accent-50 border border-accent-100 py-3">
          <p className="text-xs text-gray-500 uppercase">Total Paid</p>
          <p className="text-2xl font-bold text-accent-700">₹{totalPaid.toLocaleString('en-IN')}</p>
        </div>
      </div>

      {/* Submit Claim Panel */}
      {showSubmit && (
        <div className="card border-2 border-primary-200 mb-6">
          <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
            <FileText className="text-primary-600" size={20} /> Manual Claim Submission
          </h3>
          <p className="text-sm text-gray-500 mb-4">
            Note: Most claims are auto-triggered by our parametric monitoring system. Use this for disruptions not yet detected.
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Disruption Type *</label>
              <select 
                className="select-field"
                value={claimForm.disruption_type}
                onChange={e => setClaimForm({ ...claimForm, disruption_type: e.target.value })}
              >
                {DISRUPTION_TYPES.map(d => <option key={d.value} value={d.value}>{d.label}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Hours Lost *</label>
              <input 
                type="number" className="input-field" min="1" max="24"
                value={claimForm.hours_lost}
                onChange={e => setClaimForm({ ...claimForm, hours_lost: parseInt(e.target.value) || 0 })}
              />
            </div>
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
              <textarea 
                className="input-field" rows={3}
                placeholder="Describe the disruption and how it affected your work..."
                value={claimForm.description}
                onChange={e => setClaimForm({ ...claimForm, description: e.target.value })}
              />
            </div>
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Evidence URL (Screenshot/Photo Link)</label>
              <input 
                className="input-field" placeholder="https://..."
                value={claimForm.evidence_url}
                onChange={e => setClaimForm({ ...claimForm, evidence_url: e.target.value })}
              />
            </div>
          </div>

          <div className="flex gap-3 mt-4">
            <button onClick={handleSubmitClaim} className="btn-primary" disabled={submitting}>
              {submitting ? 'Submitting...' : 'Submit Claim'}
            </button>
            <button onClick={() => setShowSubmit(false)} className="btn-secondary">Cancel</button>
          </div>
        </div>
      )}

      {/* Filter Tabs */}
      <div className="flex gap-2 mb-4 flex-wrap">
        {['all', 'pending', 'approved', 'auto_approved', 'rejected', 'fraud_flagged'].map(f => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors
              ${filter === f ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}`}
          >
            {f === 'all' ? 'All' : f.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())}
          </button>
        ))}
      </div>

      {/* Claims List */}
      <div className="space-y-3">
        {filteredClaims.length > 0 ? filteredClaims.map(claim => {
          const config = statusConfig[claim.status] || statusConfig.pending;
          const dtype = DISRUPTION_TYPES.find(d => d.value === claim.disruption_type);
          const isExpanded = selectedClaim === claim.id;
          
          return (
            <div key={claim.id} className="card hover:shadow-md transition-shadow cursor-pointer" onClick={() => setSelectedClaim(isExpanded ? null : claim.id)}>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${config.bg}`}>
                    {dtype?.icon || <AlertTriangle size={18} />}
                  </div>
                  <div>
                    <p className="font-medium">{dtype?.label || claim.disruption_type}</p>
                    <p className="text-xs text-gray-500">
                      Claim #{claim.id} • {new Date(claim.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  {claim.payout_amount > 0 && (
                    <span className="text-lg font-bold text-green-600 flex items-center">
                      <IndianRupee size={16} />{claim.payout_amount}
                    </span>
                  )}
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${config.bg} ${config.text} inline-flex items-center gap-1`}>
                    {config.icon} {claim.status.replace('_', ' ')}
                  </span>
                </div>
              </div>

              {isExpanded && (
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <p className="text-gray-500 text-xs">Hours Lost</p>
                      <p className="font-medium">{claim.hours_lost || 'N/A'}</p>
                    </div>
                    <div>
                      <p className="text-gray-500 text-xs">Trigger Type</p>
                      <p className="font-medium">{claim.is_auto ? 'Automatic' : 'Manual'}</p>
                    </div>
                    <div>
                      <p className="text-gray-500 text-xs">Payout Amount</p>
                      <p className="font-medium text-green-600">₹{claim.payout_amount || 0}</p>
                    </div>
                    <div>
                      <p className="text-gray-500 text-xs">Fraud Score</p>
                      <p className={`font-medium ${claim.fraud_score > 0.7 ? 'text-red-600' : claim.fraud_score > 0.4 ? 'text-yellow-600' : 'text-green-600'}`}>
                        {claim.fraud_score ? `${(claim.fraud_score * 100).toFixed(0)}%` : 'N/A'}
                      </p>
                    </div>
                  </div>
                  {claim.description && (
                    <div className="mt-3 bg-gray-50 rounded-lg p-3">
                      <p className="text-xs text-gray-500 mb-1">Description</p>
                      <p className="text-sm">{claim.description}</p>
                    </div>
                  )}
                  {claim.fraud_flags && claim.fraud_flags.length > 0 && (
                    <div className="mt-3 bg-red-50 rounded-lg p-3">
                      <p className="text-xs text-red-600 font-semibold mb-1">Fraud Flags</p>
                      <ul className="text-xs text-red-600 space-y-1">
                        {claim.fraud_flags.map((flag, i) => (
                          <li key={i} className="flex items-center gap-1">
                            <AlertTriangle size={10} /> {flag}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        }) : (
          <div className="card text-center py-10">
            <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <h3 className="text-lg font-semibold text-gray-700 mb-2">
              {filter === 'all' ? 'No Claims Yet' : `No ${filter.replace('_', ' ')} Claims`}
            </h3>
            <p className="text-gray-500 text-sm">
              Claims are automatically created when disruptions are detected in your area.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
