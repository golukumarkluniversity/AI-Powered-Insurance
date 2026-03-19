import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Zap, ChevronRight, ChevronLeft, Check, Shield, User, IndianRupee, MapPin } from 'lucide-react';
import toast from 'react-hot-toast';
import { registerWorker, getPlatforms } from '../services/api';

const STEPS = ['Personal Info', 'Work Details', 'Earnings', 'Review & Pay'];

export default function Onboarding({ onLogin }) {
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [loading, setLoading] = useState(false);
  const [platforms, setPlatforms] = useState([]);
  const [cities, setCities] = useState([]);
  const [premiumQuote, setPremiumQuote] = useState(null);

  const [form, setForm] = useState({
    full_name: '',
    phone: '',
    email: '',
    password: '',
    platform: 'Zomato',
    city: 'Mumbai',
    zone: '',
    vehicle_type: 'two_wheeler',
    avg_weekly_earnings: 3000,
    avg_daily_hours: 8,
    working_days_per_week: 6,
    experience_months: 6,
    upi_id: '',
  });

  useEffect(() => {
    loadPlatforms();
  }, []);

  const loadPlatforms = async () => {
    try {
      const res = await getPlatforms();
      setPlatforms(res.data.platforms);
      setCities(res.data.cities);
    } catch {
      setPlatforms(['Zomato', 'Swiggy', 'Zepto', 'Amazon', 'Dunzo', 'Blinkit', 'BigBasket', 'Flipkart']);
      setCities(['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune']);
    }
  };

  const updateForm = (field, value) => {
    setForm(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const res = await registerWorker(form);
      toast.success('Registration successful! Welcome to GigShield!');
      setPremiumQuote(res.data.premium_quote);
      onLogin(res.data.worker, res.data.access_token);
      navigate('/');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Registration failed. Please try again.');
    }
    setLoading(false);
  };

  const canProceed = () => {
    if (step === 0) return form.full_name && form.phone.length === 10 && form.password.length >= 6;
    if (step === 1) return form.platform && form.city;
    if (step === 2) return form.avg_weekly_earnings > 0;
    return true;
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-3xl mx-auto px-6 py-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
            <Zap className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-lg">GigShield</h1>
            <p className="text-xs text-gray-500">Quick Onboarding</p>
          </div>
        </div>
      </header>

      {/* Progress */}
      <div className="bg-white border-b border-gray-100">
        <div className="max-w-3xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            {STEPS.map((s, i) => (
              <div key={s} className="flex items-center">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium
                  ${i < step ? 'bg-accent-500 text-white' : i === step ? 'bg-primary-600 text-white' : 'bg-gray-200 text-gray-500'}`}>
                  {i < step ? <Check size={16} /> : i + 1}
                </div>
                <span className={`ml-2 text-sm hidden sm:inline ${i === step ? 'text-primary-700 font-medium' : 'text-gray-500'}`}>{s}</span>
                {i < STEPS.length - 1 && <ChevronRight className="mx-3 text-gray-300" size={16} />}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Form */}
      <div className="max-w-3xl mx-auto px-6 py-8">
        <div className="card animate-fade-in">
          {/* Step 0: Personal Info */}
          {step === 0 && (
            <div>
              <div className="flex items-center gap-3 mb-6">
                <div className="w-10 h-10 rounded-lg bg-primary-50 flex items-center justify-center">
                  <User className="w-5 h-5 text-primary-600" />
                </div>
                <div>
                  <h2 className="text-xl font-bold">Personal Information</h2>
                  <p className="text-sm text-gray-500">Basic details for your GigShield account</p>
                </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
                  <input className="input-field" placeholder="Rajesh Kumar" value={form.full_name} onChange={e => updateForm('full_name', e.target.value)} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Phone Number *</label>
                  <input className="input-field" placeholder="9876543210" maxLength={10} value={form.phone} onChange={e => updateForm('phone', e.target.value.replace(/\D/g, ''))} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Email (Optional)</label>
                  <input className="input-field" type="email" placeholder="rajesh@email.com" value={form.email} onChange={e => updateForm('email', e.target.value)} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Password *</label>
                  <input className="input-field" type="password" placeholder="Min 6 characters" value={form.password} onChange={e => updateForm('password', e.target.value)} />
                </div>
              </div>
            </div>
          )}

          {/* Step 1: Work Details */}
          {step === 1 && (
            <div>
              <div className="flex items-center gap-3 mb-6">
                <div className="w-10 h-10 rounded-lg bg-accent-50 flex items-center justify-center">
                  <MapPin className="w-5 h-5 text-accent-600" />
                </div>
                <div>
                  <h2 className="text-xl font-bold">Work Details</h2>
                  <p className="text-sm text-gray-500">Your delivery platform and work location</p>
                </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Platform *</label>
                  <select className="select-field" value={form.platform} onChange={e => updateForm('platform', e.target.value)}>
                    {platforms.map(p => <option key={p} value={p}>{p}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">City *</label>
                  <select className="select-field" value={form.city} onChange={e => updateForm('city', e.target.value)}>
                    {cities.map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Zone / Area</label>
                  <input className="input-field" placeholder="e.g., Andheri West" value={form.zone} onChange={e => updateForm('zone', e.target.value)} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Vehicle Type</label>
                  <select className="select-field" value={form.vehicle_type} onChange={e => updateForm('vehicle_type', e.target.value)}>
                    <option value="two_wheeler">Two Wheeler (Bike/Scooter)</option>
                    <option value="bicycle">Bicycle</option>
                    <option value="on_foot">On Foot</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Experience (Months)</label>
                  <input className="input-field" type="number" min="0" max="240" value={form.experience_months} onChange={e => updateForm('experience_months', parseInt(e.target.value) || 0)} />
                </div>
              </div>
            </div>
          )}

          {/* Step 2: Earnings */}
          {step === 2 && (
            <div>
              <div className="flex items-center gap-3 mb-6">
                <div className="w-10 h-10 rounded-lg bg-yellow-50 flex items-center justify-center">
                  <IndianRupee className="w-5 h-5 text-yellow-600" />
                </div>
                <div>
                  <h2 className="text-xl font-bold">Earnings & Schedule</h2>
                  <p className="text-sm text-gray-500">Helps us calculate your income protection</p>
                </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Average Weekly Earnings (₹) *</label>
                  <input className="input-field" type="number" min="500" max="25000" value={form.avg_weekly_earnings} onChange={e => updateForm('avg_weekly_earnings', parseInt(e.target.value) || 0)} />
                  <p className="text-xs text-gray-500 mt-1">Your typical weekly income from deliveries</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Average Daily Hours</label>
                  <input className="input-field" type="number" min="2" max="16" value={form.avg_daily_hours} onChange={e => updateForm('avg_daily_hours', parseInt(e.target.value) || 8)} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Working Days / Week</label>
                  <select className="select-field" value={form.working_days_per_week} onChange={e => updateForm('working_days_per_week', parseInt(e.target.value))}>
                    {[3, 4, 5, 6, 7].map(d => <option key={d} value={d}>{d} days</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">UPI ID (for payouts)</label>
                  <input className="input-field" placeholder="yourname@upi" value={form.upi_id} onChange={e => updateForm('upi_id', e.target.value)} />
                </div>
              </div>
              <div className="mt-6 bg-blue-50 border border-blue-100 rounded-lg p-4">
                <p className="text-sm text-blue-800">
                  <strong>Estimated hourly rate:</strong> ₹{Math.round(form.avg_weekly_earnings / (form.working_days_per_week * form.avg_daily_hours))}/hr
                </p>
                <p className="text-xs text-blue-600 mt-1">
                  This is used to calculate your income loss during disruptions
                </p>
              </div>
            </div>
          )}

          {/* Step 3: Review */}
          {step === 3 && (
            <div>
              <div className="flex items-center gap-3 mb-6">
                <div className="w-10 h-10 rounded-lg bg-green-50 flex items-center justify-center">
                  <Shield className="w-5 h-5 text-green-600" />
                </div>
                <div>
                  <h2 className="text-xl font-bold">Review & Get Covered</h2>
                  <p className="text-sm text-gray-500">Verify your details and start your coverage</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <h3 className="font-semibold text-gray-700">Personal Details</h3>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between"><span className="text-gray-500">Name</span><span className="font-medium">{form.full_name}</span></div>
                    <div className="flex justify-between"><span className="text-gray-500">Phone</span><span className="font-medium">{form.phone}</span></div>
                    {form.email && <div className="flex justify-between"><span className="text-gray-500">Email</span><span className="font-medium">{form.email}</span></div>}
                  </div>

                  <h3 className="font-semibold text-gray-700 mt-4">Work Details</h3>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between"><span className="text-gray-500">Platform</span><span className="font-medium">{form.platform}</span></div>
                    <div className="flex justify-between"><span className="text-gray-500">City</span><span className="font-medium">{form.city}</span></div>
                    <div className="flex justify-between"><span className="text-gray-500">Vehicle</span><span className="font-medium">{form.vehicle_type.replace('_', ' ')}</span></div>
                    <div className="flex justify-between"><span className="text-gray-500">Experience</span><span className="font-medium">{form.experience_months} months</span></div>
                  </div>
                </div>

                <div className="bg-gradient-to-br from-primary-50 to-accent-50 rounded-xl p-5 border border-primary-100">
                  <h3 className="font-semibold text-primary-800 mb-3">Coverage Estimate</h3>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between"><span className="text-gray-600">Weekly Earnings</span><span className="font-bold text-lg">₹{form.avg_weekly_earnings}</span></div>
                    <div className="flex justify-between"><span className="text-gray-600">Daily Hours</span><span>{form.avg_daily_hours}h × {form.working_days_per_week} days</span></div>
                    <hr className="border-primary-100" />
                    <div className="flex justify-between"><span className="text-gray-600">Est. Weekly Premium</span><span className="font-bold text-primary-700">₹29 - ₹149</span></div>
                    <div className="flex justify-between"><span className="text-gray-600">Max Weekly Payout</span><span className="font-bold text-accent-700">Up to ₹2,500</span></div>
                  </div>
                  <p className="text-xs text-gray-500 mt-3">Exact premium calculated by AI after registration</p>
                </div>
              </div>
            </div>
          )}

          {/* Navigation */}
          <div className="flex justify-between mt-8 pt-6 border-t border-gray-100">
            <button
              onClick={() => step === 0 ? navigate('/') : setStep(step - 1)}
              className="btn-secondary flex items-center gap-2"
            >
              <ChevronLeft size={18} /> {step === 0 ? 'Back' : 'Previous'}
            </button>

            {step < 3 ? (
              <button
                onClick={() => setStep(step + 1)}
                className="btn-primary flex items-center gap-2"
                disabled={!canProceed()}
              >
                Next <ChevronRight size={18} />
              </button>
            ) : (
              <button
                onClick={handleSubmit}
                className="btn-success flex items-center gap-2 px-8"
                disabled={loading || !canProceed()}
              >
                {loading ? 'Creating...' : 'Start Coverage'} <Shield size={18} />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
