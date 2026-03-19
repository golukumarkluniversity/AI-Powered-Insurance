import React, { useState, useEffect } from 'react';
import { 
  Shield, Plus, RefreshCw, IndianRupee, Clock, CheckCircle, 
  XCircle, Calendar, ChevronDown, ChevronUp, Zap, AlertCircle
} from 'lucide-react';
import toast from 'react-hot-toast';
import { getWorkerPolicies, createPolicy, getPremiumQuote } from '../services/api';

export default function PolicyManager({ worker }) {
  const [policies, setPolicies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [quote, setQuote] = useState(null);
  const [quoteLoading, setQuoteLoading] = useState(false);
  const [creating, setCreating] = useState(false);
  const [expandedPolicy, setExpandedPolicy] = useState(null);

  const [newPolicy, setNewPolicy] = useState({
    coverage_type: 'comprehensive',
    auto_renew: true,
    weeks: 4,
  });

  useEffect(() => {
    loadPolicies();
  }, [worker.id]);

  const loadPolicies = async () => {
    setLoading(true);
    try {
      const res = await getWorkerPolicies(worker.id);
      setPolicies(res.data);
    } catch {
      toast.error('Failed to load policies');
    }
    setLoading(false);
  };

  const fetchQuote = async () => {
    setQuoteLoading(true);
    try {
      const res = await getPremiumQuote(worker.id, newPolicy.coverage_type);
      setQuote(res.data);
    } catch {
      toast.error('Failed to get premium quote');
    }
    setQuoteLoading(false);
  };

  const handleCreate = async () => {
    setCreating(true);
    try {
      await createPolicy({
        worker_id: worker.id,
        coverage_type: newPolicy.coverage_type,
        auto_renew: newPolicy.auto_renew,
      });
      toast.success('Policy created! Coverage is now active.');
      setShowCreate(false);
      setQuote(null);
      loadPolicies();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to create policy');
    }
    setCreating(false);
  };

  const activePolicies = policies.filter(p => p.status === 'active');
  const expiredPolicies = policies.filter(p => p.status !== 'active');

  const getStatusConfig = (status) => {
    const configs = {
      active: { color: 'bg-green-100 text-green-700 border-green-200', icon: <CheckCircle size={14} /> },
      expired: { color: 'bg-gray-100 text-gray-600 border-gray-200', icon: <Clock size={14} /> },
      cancelled: { color: 'bg-red-100 text-red-700 border-red-200', icon: <XCircle size={14} /> },
    };
    return configs[status] || configs.expired;
  };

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
          <h1 className="text-2xl font-bold">Policy Manager</h1>
          <p className="text-gray-500">Manage your income protection coverage</p>
        </div>
        <button 
          onClick={() => { setShowCreate(!showCreate); if (!showCreate) fetchQuote(); }} 
          className="btn-primary flex items-center gap-2 mt-4 sm:mt-0"
        >
          <Plus size={16} /> New Policy
        </button>
      </div>

      {/* Create Policy Panel */}
      {showCreate && (
        <div className="card border-2 border-primary-200 mb-6">
          <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
            <Zap className="text-primary-600" size={20} /> Create New Policy
          </h3>
          
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Coverage Type</label>
                <select 
                  className="select-field"
                  value={newPolicy.coverage_type} 
                  onChange={e => { setNewPolicy({ ...newPolicy, coverage_type: e.target.value }); }}
                >
                  <option value="comprehensive">Comprehensive (All Disruptions)</option>
                  <option value="weather_only">Weather Only</option>
                  <option value="basic">Basic Coverage</option>
                </select>
              </div>
              <div className="flex items-center gap-3">
                <input 
                  type="checkbox" 
                  id="autoRenew"
                  className="w-4 h-4 text-primary-600 rounded"
                  checked={newPolicy.auto_renew}
                  onChange={e => setNewPolicy({ ...newPolicy, auto_renew: e.target.checked })}
                />
                <label htmlFor="autoRenew" className="text-sm text-gray-700">Enable auto-renewal (weekly)</label>
              </div>
              <button onClick={fetchQuote} className="btn-secondary text-sm" disabled={quoteLoading}>
                {quoteLoading ? 'Calculating...' : 'Recalculate Premium'}
              </button>
            </div>

            {/* Premium Quote */}
            {quote && (
              <div className="bg-gradient-to-br from-primary-50 to-accent-50 rounded-xl p-5 border border-primary-100">
                <h4 className="font-semibold text-primary-800 mb-3">AI Premium Quote</h4>
                <div className="text-center mb-4">
                  <p className="text-4xl font-extrabold text-primary-700">₹{quote.weekly_premium}</p>
                  <p className="text-sm text-gray-600">/week</p>
                </div>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Base Premium</span>
                    <span>₹{quote.base_premium || 49}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Risk Multiplier</span>
                    <span>{quote.risk_multiplier || '1.0'}x</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">City Factor</span>
                    <span>{quote.city_multiplier || '1.0'}x</span>
                  </div>
                  {quote.loyalty_discount > 0 && (
                    <div className="flex justify-between text-green-600">
                      <span>Loyalty Discount</span>
                      <span>-{(quote.loyalty_discount * 100).toFixed(0)}%</span>
                    </div>
                  )}
                  <hr className="border-primary-200" />
                  <div className="flex justify-between font-semibold">
                    <span>Max Weekly Payout</span>
                    <span className="text-accent-700">₹{quote.max_payout || 2000}</span>
                  </div>
                </div>
                <button 
                  onClick={handleCreate} 
                  className="btn-success w-full mt-4 flex items-center justify-center gap-2"
                  disabled={creating}
                >
                  {creating ? 'Creating...' : 'Activate Coverage'} <Shield size={16} />
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Active Policies */}
      {activePolicies.length > 0 && (
        <div className="mb-6">
          <h3 className="font-semibold text-sm text-gray-500 uppercase tracking-wide mb-3">
            Active Coverage ({activePolicies.length})
          </h3>
          <div className="space-y-3">
            {activePolicies.map(policy => {
              const config = getStatusConfig(policy.status);
              const isExpanded = expandedPolicy === policy.id;
              return (
                <div key={policy.id} className="card border-2 border-green-200">
                  <div 
                    className="flex items-center justify-between cursor-pointer"
                    onClick={() => setExpandedPolicy(isExpanded ? null : policy.id)}
                  >
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center">
                        <Shield className="text-green-600" size={20} />
                      </div>
                      <div>
                        <p className="font-semibold">Policy #{policy.id}</p>
                        <p className="text-sm text-gray-500">{policy.coverage_type || 'Comprehensive'} Coverage</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-4">
                      <div className="text-right">
                        <p className="font-bold text-lg text-primary-700">₹{policy.weekly_premium}/wk</p>
                        <span className={`text-xs px-2 py-0.5 rounded-full border ${config.color} inline-flex items-center gap-1`}>
                          {config.icon} {policy.status}
                        </span>
                      </div>
                      {isExpanded ? <ChevronUp size={18} className="text-gray-400" /> : <ChevronDown size={18} className="text-gray-400" />}
                    </div>
                  </div>
                  
                  {isExpanded && (
                    <div className="mt-4 pt-4 border-t border-gray-100 grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                      <div>
                        <p className="text-gray-500 text-xs">Start Date</p>
                        <p className="font-medium">{new Date(policy.start_date).toLocaleDateString('en-IN')}</p>
                      </div>
                      <div>
                        <p className="text-gray-500 text-xs">End Date</p>
                        <p className="font-medium">{new Date(policy.end_date).toLocaleDateString('en-IN')}</p>
                      </div>
                      <div>
                        <p className="text-gray-500 text-xs">Max Payout</p>
                        <p className="font-medium text-accent-700">₹{policy.max_weekly_payout}</p>
                      </div>
                      <div>
                        <p className="text-gray-500 text-xs">Auto-Renew</p>
                        <p className="font-medium">{policy.auto_renew ? 'Yes' : 'No'}</p>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* No Active Policy Alert */}
      {activePolicies.length === 0 && !showCreate && (
        <div className="card border-2 border-dashed border-yellow-300 bg-yellow-50 mb-6">
          <div className="flex items-center gap-3">
            <AlertCircle className="text-yellow-600 flex-shrink-0" size={24} />
            <div>
              <p className="font-semibold text-yellow-800">No Active Coverage</p>
              <p className="text-sm text-yellow-700">You're not protected against income disruptions. Create a policy to get started.</p>
            </div>
          </div>
        </div>
      )}

      {/* Expired Policies */}
      {expiredPolicies.length > 0 && (
        <div>
          <h3 className="font-semibold text-sm text-gray-500 uppercase tracking-wide mb-3">
            Past Policies ({expiredPolicies.length})
          </h3>
          <div className="space-y-2">
            {expiredPolicies.map(policy => {
              const config = getStatusConfig(policy.status);
              return (
                <div key={policy.id} className="card bg-gray-50 py-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <Shield className="text-gray-400" size={18} />
                      <div>
                        <p className="text-sm font-medium text-gray-700">Policy #{policy.id}</p>
                        <p className="text-xs text-gray-500">
                          {new Date(policy.start_date).toLocaleDateString('en-IN')} — {new Date(policy.end_date).toLocaleDateString('en-IN')}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className="text-sm text-gray-600">₹{policy.weekly_premium}/wk</span>
                      <span className={`text-xs px-2 py-0.5 rounded-full border ${config.color} inline-flex items-center gap-1`}>
                        {config.icon} {policy.status}
                      </span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
