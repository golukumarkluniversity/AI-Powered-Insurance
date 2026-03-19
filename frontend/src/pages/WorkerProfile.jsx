import React, { useState, useEffect } from 'react';
import { 
  User, Shield, MapPin, Smartphone, Clock, IndianRupee, 
  Bike, TrendingUp, Edit, Save, X, RefreshCw, Award
} from 'lucide-react';
import toast from 'react-hot-toast';
import { getWorker, getRiskAssessment, updateWorker, getPlatforms } from '../services/api';

export default function WorkerProfile({ worker, setWorker }) {
  const [profile, setProfile] = useState(null);
  const [risk, setRisk] = useState(null);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState({});
  const [loading, setLoading] = useState(true);
  const [platforms, setPlatforms] = useState([]);
  const [cities, setCities] = useState([]);

  useEffect(() => {
    loadProfile();
  }, [worker.id]);

  const loadProfile = async () => {
    setLoading(true);
    try {
      const [workerRes, riskRes, platformRes] = await Promise.all([
        getWorker(worker.id),
        getRiskAssessment(worker.id),
        getPlatforms()
      ]);
      setProfile(workerRes.data);
      setRisk(riskRes.data);
      setPlatforms(platformRes.data.platforms);
      setCities(platformRes.data.cities);
      setForm(workerRes.data);
    } catch (err) {
      toast.error('Failed to load profile');
    }
    setLoading(false);
  };

  const handleSave = async () => {
    try {
      const res = await updateWorker(worker.id, {
        platform: form.platform,
        city: form.city,
        zone: form.zone,
        vehicle_type: form.vehicle_type,
        avg_weekly_earnings: form.avg_weekly_earnings,
        avg_daily_hours: form.avg_daily_hours,
        working_days_per_week: form.working_days_per_week,
        upi_id: form.upi_id,
      });
      setProfile(res.data);
      setForm(res.data);
      setWorker(res.data);
      setEditing(false);
      toast.success('Profile updated successfully!');
      // Reload risk assessment
      const riskRes = await getRiskAssessment(worker.id);
      setRisk(riskRes.data);
    } catch (err) {
      toast.error('Update failed');
    }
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
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Worker Profile</h1>
          <p className="text-gray-500">Manage your details and view risk assessment</p>
        </div>
        {!editing ? (
          <button onClick={() => setEditing(true)} className="btn-secondary flex items-center gap-2">
            <Edit size={16} /> Edit Profile
          </button>
        ) : (
          <div className="flex gap-2">
            <button onClick={() => { setEditing(false); setForm(profile); }} className="btn-secondary flex items-center gap-2">
              <X size={16} /> Cancel
            </button>
            <button onClick={handleSave} className="btn-primary flex items-center gap-2">
              <Save size={16} /> Save
            </button>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Profile Card */}
        <div className="lg:col-span-2">
          <div className="card">
            <div className="flex items-center gap-4 mb-6 pb-6 border-b border-gray-100">
              <div className="w-16 h-16 rounded-full bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center text-white text-2xl font-bold">
                {profile?.full_name?.charAt(0) || 'W'}
              </div>
              <div>
                <h2 className="text-xl font-bold">{profile?.full_name}</h2>
                <p className="text-gray-500">{profile?.platform} • {profile?.city}</p>
                <span className={`text-xs px-2 py-1 rounded-full font-medium mt-1 inline-block
                  ${profile?.status === 'active' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'}`}>
                  {profile?.status}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Personal Section */}
              <div>
                <h3 className="font-semibold text-gray-700 mb-3 flex items-center gap-2">
                  <User size={16} /> Personal Details
                </h3>
                <div className="space-y-3">
                  <div className="flex items-center gap-3">
                    <Smartphone className="text-gray-400 flex-shrink-0" size={16} />
                    <div>
                      <p className="text-xs text-gray-500">Phone</p>
                      <p className="text-sm font-medium">{profile?.phone}</p>
                    </div>
                  </div>
                  {profile?.email && (
                    <div className="flex items-center gap-3">
                      <User className="text-gray-400 flex-shrink-0" size={16} />
                      <div>
                        <p className="text-xs text-gray-500">Email</p>
                        <p className="text-sm font-medium">{profile?.email}</p>
                      </div>
                    </div>
                  )}
                  <div className="flex items-center gap-3">
                    <Clock className="text-gray-400 flex-shrink-0" size={16} />
                    <div>
                      <p className="text-xs text-gray-500">Joined</p>
                      <p className="text-sm font-medium">{new Date(profile?.created_at).toLocaleDateString('en-IN')}</p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Work Section */}
              <div>
                <h3 className="font-semibold text-gray-700 mb-3 flex items-center gap-2">
                  <Bike size={16} /> Work Details
                </h3>
                <div className="space-y-3">
                  {editing ? (
                    <>
                      <div>
                        <label className="text-xs text-gray-500">Platform</label>
                        <select className="select-field mt-1" value={form.platform} onChange={e => setForm({ ...form, platform: e.target.value })}>
                          {platforms.map(p => <option key={p} value={p}>{p}</option>)}
                        </select>
                      </div>
                      <div>
                        <label className="text-xs text-gray-500">City</label>
                        <select className="select-field mt-1" value={form.city} onChange={e => setForm({ ...form, city: e.target.value })}>
                          {cities.map(c => <option key={c} value={c}>{c}</option>)}
                        </select>
                      </div>
                      <div>
                        <label className="text-xs text-gray-500">Vehicle Type</label>
                        <select className="select-field mt-1" value={form.vehicle_type} onChange={e => setForm({ ...form, vehicle_type: e.target.value })}>
                          <option value="two_wheeler">Two Wheeler</option>
                          <option value="bicycle">Bicycle</option>
                          <option value="on_foot">On Foot</option>
                        </select>
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="flex items-center gap-3">
                        <MapPin className="text-gray-400 flex-shrink-0" size={16} />
                        <div>
                          <p className="text-xs text-gray-500">Location</p>
                          <p className="text-sm font-medium">{profile?.city}{profile?.zone ? `, ${profile.zone}` : ''}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-3">
                        <Bike className="text-gray-400 flex-shrink-0" size={16} />
                        <div>
                          <p className="text-xs text-gray-500">Vehicle</p>
                          <p className="text-sm font-medium capitalize">{profile?.vehicle_type?.replace('_', ' ')}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-3">
                        <Award className="text-gray-400 flex-shrink-0" size={16} />
                        <div>
                          <p className="text-xs text-gray-500">Experience</p>
                          <p className="text-sm font-medium">{profile?.experience_months || 0} months</p>
                        </div>
                      </div>
                    </>
                  )}
                </div>
              </div>

              {/* Earnings Section */}
              <div>
                <h3 className="font-semibold text-gray-700 mb-3 flex items-center gap-2">
                  <IndianRupee size={16} /> Earnings
                </h3>
                {editing ? (
                  <div className="space-y-3">
                    <div>
                      <label className="text-xs text-gray-500">Weekly Earnings (₹)</label>
                      <input className="input-field mt-1" type="number" value={form.avg_weekly_earnings} onChange={e => setForm({ ...form, avg_weekly_earnings: parseInt(e.target.value) || 0 })} />
                    </div>
                    <div>
                      <label className="text-xs text-gray-500">Daily Hours</label>
                      <input className="input-field mt-1" type="number" value={form.avg_daily_hours} onChange={e => setForm({ ...form, avg_daily_hours: parseInt(e.target.value) || 8 })} />
                    </div>
                    <div>
                      <label className="text-xs text-gray-500">UPI ID</label>
                      <input className="input-field mt-1" value={form.upi_id || ''} onChange={e => setForm({ ...form, upi_id: e.target.value })} />
                    </div>
                  </div>
                ) : (
                  <div className="space-y-3">
                    <div className="flex items-center gap-3">
                      <IndianRupee className="text-gray-400 flex-shrink-0" size={16} />
                      <div>
                        <p className="text-xs text-gray-500">Weekly Earnings</p>
                        <p className="text-sm font-medium">₹{profile?.avg_weekly_earnings?.toLocaleString('en-IN')}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <Clock className="text-gray-400 flex-shrink-0" size={16} />
                      <div>
                        <p className="text-xs text-gray-500">Schedule</p>
                        <p className="text-sm font-medium">{profile?.avg_daily_hours}h/day, {profile?.working_days_per_week} days/week</p>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Right Column - Risk Assessment */}
        <div className="space-y-6">
          {risk && (
            <div className="card border-2 border-purple-200">
              <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
                <TrendingUp className="text-purple-600" size={20} /> AI Risk Assessment
              </h3>
              
              <div className="mb-6">
                <div className="text-center mb-4">
                  <div className="relative w-32 h-32 mx-auto">
                    <svg className="w-32 h-32 -rotate-90" viewBox="0 0 120 120">
                      <circle cx="60" cy="60" r="50" fill="none" stroke="#e5e7eb" strokeWidth="10" />
                      <circle cx="60" cy="60" r="50" fill="none" 
                        stroke={risk.risk_score < 0.3 ? '#22c55e' : risk.risk_score < 0.6 ? '#eab308' : '#ef4444'} 
                        strokeWidth="10" strokeLinecap="round"
                        strokeDasharray={`${risk.risk_score * 314} 314`} />
                    </svg>
                    <div className="absolute inset-0 flex items-center justify-center flex-col">
                      <span className="text-3xl font-bold">{(risk.risk_score * 100).toFixed(0)}</span>
                      <span className="text-xs text-gray-500">Risk Score</span>
                    </div>
                  </div>
                </div>
                <p className="text-center">
                  <span className={`text-sm font-semibold px-3 py-1 rounded-full
                    ${risk.risk_level === 'low' ? 'bg-green-100 text-green-700' 
                    : risk.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-700' 
                    : 'bg-red-100 text-red-700'}`}>
                    {risk.risk_level?.toUpperCase()} RISK
                  </span>
                </p>
              </div>

              {/* Risk Factors */}
              {risk.factors && (
                <div className="space-y-3">
                  <h4 className="text-sm font-semibold text-gray-700">Risk Factors</h4>
                  {Object.entries(risk.factors).map(([key, value]) => (
                    <div key={key}>
                      <div className="flex justify-between text-xs mb-1">
                        <span className="text-gray-500 capitalize">{key.replace(/_/g, ' ')}</span>
                        <span className="font-medium">{(value * 100).toFixed(0)}%</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div 
                          className={`h-2 rounded-full ${value < 0.3 ? 'bg-green-400' : value < 0.6 ? 'bg-yellow-400' : 'bg-red-400'}`}
                          style={{ width: `${Math.min(value * 100, 100)}%` }}
                        ></div>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {risk.recommendations && risk.recommendations.length > 0 && (
                <div className="mt-4 bg-blue-50 rounded-lg p-3">
                  <h4 className="text-sm font-semibold text-blue-800 mb-2">Recommendations</h4>
                  <ul className="text-xs text-blue-700 space-y-1">
                    {risk.recommendations.map((rec, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <Shield size={12} className="mt-0.5 flex-shrink-0" /> {rec}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
