import React, { useState, useEffect } from 'react';
import { 
  BarChart3, TrendingUp, Users, Shield, IndianRupee, AlertTriangle,
  RefreshCw, MapPin, CloudRain, Calendar, PieChart, Activity
} from 'lucide-react';
import { 
  BarChart, Bar, LineChart, Line, PieChart as RePieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  AreaChart, Area
} from 'recharts';
import toast from 'react-hot-toast';
import { getDashboard, getCityAnalytics, getDisruptionHistory } from '../services/api';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4', '#f97316'];

export default function AnalyticsDashboard() {
  const [dashboard, setDashboard] = useState(null);
  const [cityData, setCityData] = useState([]);
  const [disruptions, setDisruptions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState('30d');

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    setLoading(true);
    try {
      const [dashRes, cityRes, disruptRes] = await Promise.all([
        getDashboard(),
        getCityAnalytics(),
        getDisruptionHistory(),
      ]);
      setDashboard(dashRes.data);
      setCityData(cityRes.data || []);
      setDisruptions(disruptRes.data || []);
    } catch (err) {
      console.error(err);
      toast.error('Failed to load analytics');
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <RefreshCw className="w-8 h-8 animate-spin text-primary-500" />
      </div>
    );
  }

  // Prepare chart data
  const claimsByType = disruptions.reduce((acc, d) => {
    const type = d.disruption_type || 'unknown';
    acc[type] = (acc[type] || 0) + 1;
    return acc;
  }, {});
  
  const pieData = Object.entries(claimsByType).map(([name, value]) => ({ 
    name: name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()), 
    value 
  }));

  const cityChartData = cityData.map(c => ({
    city: c.city || c.name,
    workers: c.worker_count || c.workers || 0,
    claims: c.claim_count || c.claims || 0,
    risk: ((c.avg_risk || c.risk_score || 0) * 100).toFixed(0),
  }));

  // Monthly trends (mock)
  const monthlyTrends = [
    { month: 'Jul', claims: 12, payouts: 8500, premiums: 4200 },
    { month: 'Aug', claims: 25, payouts: 18200, premiums: 4800 },
    { month: 'Sep', claims: 18, payouts: 12400, premiums: 5100 },
    { month: 'Oct', claims: 8, payouts: 5600, premiums: 5300 },
    { month: 'Nov', claims: 15, payouts: 10200, premiums: 5500 },
    { month: 'Dec', claims: 22, payouts: 16800, premiums: 5200 },
    { month: 'Jan', claims: 10, payouts: 7200, premiums: 5800 },
  ];

  return (
    <div className="animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Analytics Dashboard</h1>
          <p className="text-gray-500">Platform performance & insights</p>
        </div>
        <div className="flex gap-3 mt-4 sm:mt-0">
          <div className="flex bg-gray-100 rounded-lg p-1">
            {['7d', '30d', '90d', 'All'].map(range => (
              <button 
                key={range}
                onClick={() => setTimeRange(range)}
                className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${timeRange === range ? 'bg-white shadow-sm' : ''}`}
              >{range}</button>
            ))}
          </div>
          <button onClick={loadAnalytics} className="btn-secondary flex items-center gap-2">
            <RefreshCw size={16} /> Refresh
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      {dashboard && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
          <div className="card bg-gradient-to-br from-blue-50 to-indigo-50 border border-blue-100">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-gray-500 uppercase">Workers</p>
                <p className="text-2xl font-bold text-blue-700">{dashboard.total_workers}</p>
              </div>
              <Users className="text-blue-400" size={24} />
            </div>
          </div>
          <div className="card bg-gradient-to-br from-green-50 to-emerald-50 border border-green-100">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-gray-500 uppercase">Active Policies</p>
                <p className="text-2xl font-bold text-green-700">{dashboard.active_policies}</p>
              </div>
              <Shield className="text-green-400" size={24} />
            </div>
          </div>
          <div className="card bg-gradient-to-br from-yellow-50 to-amber-50 border border-yellow-100">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-gray-500 uppercase">Total Claims</p>
                <p className="text-2xl font-bold text-yellow-700">{dashboard.total_claims}</p>
              </div>
              <AlertTriangle className="text-yellow-400" size={24} />
            </div>
          </div>
          <div className="card bg-gradient-to-br from-purple-50 to-violet-50 border border-purple-100">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-gray-500 uppercase">Payouts</p>
                <p className="text-2xl font-bold text-purple-700">₹{((dashboard.total_payouts || 0) / 1000).toFixed(1)}K</p>
              </div>
              <IndianRupee className="text-purple-400" size={24} />
            </div>
          </div>
          <div className="card bg-gradient-to-br from-red-50 to-rose-50 border border-red-100">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-gray-500 uppercase">Disruptions</p>
                <p className="text-2xl font-bold text-red-700">{disruptions.length}</p>
              </div>
              <CloudRain className="text-red-400" size={24} />
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Claims & Payouts Trend */}
        <div className="card">
          <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
            <TrendingUp className="text-primary-500" size={20} /> Claims & Revenue Trend
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={monthlyTrends}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="month" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend />
              <Area type="monotone" dataKey="premiums" name="Premiums (₹)" stackId="1" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.3} />
              <Area type="monotone" dataKey="payouts" name="Payouts (₹)" stackId="2" stroke="#ef4444" fill="#ef4444" fillOpacity={0.3} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Disruption Type Distribution */}
        <div className="card">
          <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
            <PieChart className="text-purple-500" size={20} /> Disruption Types
          </h3>
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <RePieChart>
                <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>
                  {pieData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
              </RePieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">No disruption data available</div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Claims by Month */}
        <div className="card">
          <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
            <BarChart3 className="text-accent-500" size={20} /> Monthly Claims
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={monthlyTrends}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="month" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="claims" name="Claims" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* City-wise Workers & Claims */}
        <div className="card">
          <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
            <MapPin className="text-red-500" size={20} /> City-wise Distribution
          </h3>
          {cityChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={cityChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="city" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="workers" name="Workers" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="claims" name="Claims" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">No city data available</div>
          )}
        </div>
      </div>

      {/* Recent Disruptions Table */}
      <div className="card">
        <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
          <Activity className="text-red-500" size={20} /> Recent Disruption Events
        </h3>
        {disruptions.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-gray-500 uppercase border-b border-gray-100">
                  <th className="py-3 px-2">Type</th>
                  <th className="py-3 px-2">City</th>
                  <th className="py-3 px-2">Severity</th>
                  <th className="py-3 px-2">Affected Workers</th>
                  <th className="py-3 px-2">Date</th>
                </tr>
              </thead>
              <tbody>
                {disruptions.slice(0, 10).map((d, i) => (
                  <tr key={i} className="border-b border-gray-50 hover:bg-gray-50">
                    <td className="py-3 px-2 font-medium capitalize">{(d.disruption_type || d.type || '').replace(/_/g, ' ')}</td>
                    <td className="py-3 px-2">{d.city}</td>
                    <td className="py-3 px-2">
                      <span className={`px-2 py-0.5 rounded-full text-xs font-medium
                        ${d.severity === 'extreme' || d.severity === 'critical' ? 'bg-red-100 text-red-700' 
                        : d.severity === 'high' ? 'bg-orange-100 text-orange-700' 
                        : d.severity === 'moderate' ? 'bg-yellow-100 text-yellow-700'
                        : 'bg-green-100 text-green-700'}`}>
                        {d.severity || 'moderate'}
                      </span>
                    </td>
                    <td className="py-3 px-2">{d.affected_workers || d.workers_affected || '-'}</td>
                    <td className="py-3 px-2 text-gray-500">{new Date(d.created_at || d.timestamp).toLocaleDateString('en-IN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-400 text-center py-8">No disruption events recorded</p>
        )}
      </div>
    </div>
  );
}
