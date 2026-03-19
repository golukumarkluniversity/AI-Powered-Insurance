import React, { useState, useEffect } from 'react';
import { 
  CloudRain, ThermometerSun, Wind, Droplets, Eye, AlertTriangle, 
  RefreshCw, MapPin, Clock, Zap, TrendingUp, Shield, Sun
} from 'lucide-react';
import toast from 'react-hot-toast';
import { getWeather, getDisruptionPredictions, checkTriggers } from '../services/api';

const CITIES = [
  'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 
  'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow',
  'Chandigarh', 'Bhopal', 'Kochi', 'Guwahati', 'Vizag'
];

export default function WeatherMonitor({ worker }) {
  const [selectedCity, setSelectedCity] = useState(worker?.city || 'Mumbai');
  const [weather, setWeather] = useState(null);
  const [predictions, setPredictions] = useState(null);
  const [allCityWeather, setAllCityWeather] = useState({});
  const [loading, setLoading] = useState(true);
  const [triggerLoading, setTriggerLoading] = useState(false);
  const [view, setView] = useState('detail'); // detail | overview

  useEffect(() => {
    loadWeather();
  }, [selectedCity]);

  const loadWeather = async () => {
    setLoading(true);
    try {
      const [weatherRes, predRes] = await Promise.all([
        getWeather(selectedCity),
        getDisruptionPredictions(selectedCity),
      ]);
      setWeather(weatherRes.data);
      setPredictions(predRes.data);
    } catch (err) {
      toast.error('Failed to load weather data');
    }
    setLoading(false);
  };

  const loadAllCities = async () => {
    const results = {};
    for (const city of CITIES.slice(0, 8)) {
      try {
        const res = await getWeather(city);
        results[city] = res.data;
      } catch { /* skip */ }
    }
    setAllCityWeather(results);
  };

  useEffect(() => {
    if (view === 'overview') loadAllCities();
  }, [view]);

  const handleCheckTriggers = async () => {
    setTriggerLoading(true);
    try {
      const res = await checkTriggers();
      if (res.data.events_detected > 0) {
        toast.success(`${res.data.events_detected} disruption(s) detected!`);
      } else {
        toast.success('No disruptions detected. All safe!');
      }
    } catch {
      toast.error('Trigger check failed');
    }
    setTriggerLoading(false);
  };

  const getTemperatureColor = (temp) => {
    if (temp >= 42) return 'text-red-600 bg-red-50';
    if (temp >= 35) return 'text-orange-600 bg-orange-50';
    if (temp >= 25) return 'text-yellow-600 bg-yellow-50';
    return 'text-blue-600 bg-blue-50';
  };

  const getAQILevel = (aqi) => {
    if (aqi >= 300) return { label: 'Hazardous', color: 'text-red-700 bg-red-100' };
    if (aqi >= 200) return { label: 'Very Unhealthy', color: 'text-red-600 bg-red-50' };
    if (aqi >= 150) return { label: 'Unhealthy', color: 'text-orange-600 bg-orange-50' };
    if (aqi >= 100) return { label: 'Moderate', color: 'text-yellow-600 bg-yellow-50' };
    return { label: 'Good', color: 'text-green-600 bg-green-50' };
  };

  const getRainfallSeverity = (mm) => {
    if (mm >= 50) return { label: 'Extreme', color: 'text-red-600' };
    if (mm >= 30) return { label: 'Heavy', color: 'text-orange-600' };
    if (mm >= 10) return { label: 'Moderate', color: 'text-yellow-600' };
    if (mm > 0) return { label: 'Light', color: 'text-blue-600' };
    return { label: 'None', color: 'text-gray-500' };
  };

  return (
    <div className="animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Weather Monitor</h1>
          <p className="text-gray-500">Real-time conditions & disruption predictions</p>
        </div>
        <div className="flex gap-3 mt-4 sm:mt-0">
          <div className="flex bg-gray-100 rounded-lg p-1">
            <button 
              onClick={() => setView('detail')}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${view === 'detail' ? 'bg-white shadow-sm' : ''}`}
            >Detail</button>
            <button 
              onClick={() => setView('overview')}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${view === 'overview' ? 'bg-white shadow-sm' : ''}`}
            >All Cities</button>
          </div>
          <button onClick={handleCheckTriggers} className="btn-primary flex items-center gap-2" disabled={triggerLoading}>
            {triggerLoading ? <RefreshCw size={16} className="animate-spin" /> : <Zap size={16} />}
            Run Triggers
          </button>
        </div>
      </div>

      {view === 'detail' ? (
        <>
          {/* City Selector */}
          <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
            {CITIES.map(city => (
              <button
                key={city}
                onClick={() => setSelectedCity(city)}
                className={`px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors
                  ${selectedCity === city ? 'bg-primary-600 text-white' : 'bg-gray-100 hover:bg-gray-200 text-gray-700'}`}
              >
                {city}
              </button>
            ))}
          </div>

          {loading ? (
            <div className="flex items-center justify-center h-64">
              <RefreshCw className="w-8 h-8 animate-spin text-primary-500" />
            </div>
          ) : weather && (
            <>
              {/* Current Conditions */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
                <div className="lg:col-span-2  card">
                  <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
                    <MapPin className="text-primary-500" size={20} /> Current Conditions — {selectedCity}
                  </h3>
                  <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                    <div className={`rounded-xl p-4 ${getTemperatureColor(weather.temperature)}`}>
                      <div className="flex items-center gap-2 mb-2">
                        <ThermometerSun size={20} />
                        <span className="text-sm font-medium">Temperature</span>
                      </div>
                      <p className="text-3xl font-bold">{weather.temperature}°C</p>
                      {weather.temperature >= 42 && (
                        <p className="text-xs mt-1 flex items-center gap-1"><AlertTriangle size={12} /> Extreme Heat Alert</p>
                      )}
                    </div>

                    <div className={`rounded-xl p-4 ${weather.humidity > 80 ? 'bg-blue-100 text-blue-700' : 'bg-blue-50 text-blue-600'}`}>
                      <div className="flex items-center gap-2 mb-2">
                        <Droplets size={20} />
                        <span className="text-sm font-medium">Humidity</span>
                      </div>
                      <p className="text-3xl font-bold">{weather.humidity}%</p>
                    </div>

                    <div className={`rounded-xl p-4 ${weather.wind_speed > 40 ? 'bg-gray-200 text-gray-800' : 'bg-gray-50 text-gray-600'}`}>
                      <div className="flex items-center gap-2 mb-2">
                        <Wind size={20} />
                        <span className="text-sm font-medium">Wind</span>
                      </div>
                      <p className="text-3xl font-bold">{weather.wind_speed} <span className="text-sm">km/h</span></p>
                    </div>

                    <div className={`rounded-xl p-4 ${getAQILevel(weather.aqi).color}`}>
                      <div className="flex items-center gap-2 mb-2">
                        <Eye size={20} />
                        <span className="text-sm font-medium">AQI</span>
                      </div>
                      <p className="text-3xl font-bold">{weather.aqi}</p>
                      <p className="text-xs mt-1">{getAQILevel(weather.aqi).label}</p>
                    </div>

                    <div className={`rounded-xl p-4 ${weather.rainfall > 0 ? 'bg-cyan-50 text-cyan-600' : 'bg-gray-50 text-gray-500'}`}>
                      <div className="flex items-center gap-2 mb-2">
                        <CloudRain size={20} />
                        <span className="text-sm font-medium">Rainfall</span>
                      </div>
                      <p className="text-3xl font-bold">{weather.rainfall} <span className="text-sm">mm/hr</span></p>
                      <p className="text-xs mt-1">{getRainfallSeverity(weather.rainfall).label}</p>
                    </div>

                    <div className="rounded-xl p-4 bg-yellow-50 text-yellow-600">
                      <div className="flex items-center gap-2 mb-2">
                        <Eye size={20} />
                        <span className="text-sm font-medium">Visibility</span>
                      </div>
                      <p className="text-3xl font-bold">{weather.visibility || '> 5'} <span className="text-sm">km</span></p>
                    </div>
                  </div>

                  {/* Alerts */}
                  {weather.alerts && weather.alerts.length > 0 && (
                    <div className="mt-4 space-y-2">
                      {weather.alerts.map((alert, i) => (
                        <div key={i} className="flex items-center gap-2 bg-red-50 border border-red-200 rounded-lg p-3">
                          <AlertTriangle className="text-red-600 flex-shrink-0" size={18} />
                          <span className="text-sm text-red-700 font-medium">{alert}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Disruption Thresholds */}
                <div className="card">
                  <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
                    <Shield className="text-yellow-500" size={20} /> Trigger Thresholds
                  </h3>
                  <div className="space-y-3">
                    {[
                      { label: 'Extreme Heat', thresh: '≥ 42°C', current: `${weather.temperature}°C`, active: weather.temperature >= 42, icon: <ThermometerSun size={14} /> },
                      { label: 'Heavy Rain', thresh: '≥ 50 mm/hr', current: `${weather.rainfall} mm/hr`, active: weather.rainfall >= 50, icon: <CloudRain size={14} /> },
                      { label: 'Severe AQI', thresh: '≥ 300', current: `${weather.aqi}`, active: weather.aqi >= 300, icon: <Eye size={14} /> },
                      { label: 'High Wind', thresh: '≥ 60 km/h', current: `${weather.wind_speed} km/h`, active: weather.wind_speed >= 60, icon: <Wind size={14} /> },
                      { label: 'Low Visibility', thresh: '< 0.5 km', current: `${weather.visibility || 5} km`, active: (weather.visibility || 5) < 0.5, icon: <Eye size={14} /> },
                    ].map(item => (
                      <div key={item.label} className={`p-3 rounded-lg border ${item.active ? 'border-red-200 bg-red-50' : 'border-gray-100 bg-gray-50'}`}>
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            {item.icon}
                            <span className="text-sm font-medium">{item.label}</span>
                          </div>
                          {item.active ? (
                            <span className="badge-danger text-xs">TRIGGERED</span>
                          ) : (
                            <span className="badge text-xs bg-gray-100 text-gray-600">Safe</span>
                          )}
                        </div>
                        <div className="flex justify-between text-xs mt-1 text-gray-500">
                          <span>Threshold: {item.thresh}</span>
                          <span>Current: {item.current}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Predictions */}
              {predictions && predictions.predictions && (
                <div className="card">
                  <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
                    <TrendingUp className="text-purple-500" size={20} /> 7-Day Disruption Predictions — {selectedCity}
                  </h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-7 gap-3">
                    {predictions.predictions.slice(0, 7).map((pred, i) => (
                      <div key={i} className={`rounded-xl p-4 text-center border ${pred.probability > 0.6 ? 'border-red-200 bg-red-50' : pred.probability > 0.3 ? 'border-yellow-200 bg-yellow-50' : 'border-green-200 bg-green-50'}`}>
                        <p className="text-xs text-gray-500 mb-1">{pred.date || `Day ${i + 1}`}</p>
                        <div className="flex justify-center mb-2">
                          {pred.probability > 0.6 ? <AlertTriangle className="text-red-500" size={24} /> 
                          : pred.probability > 0.3 ? <CloudRain className="text-yellow-500" size={24} /> 
                          : <Sun className="text-green-500" size={24} />}
                        </div>
                        <p className={`text-xl font-bold ${pred.probability > 0.6 ? 'text-red-600' : pred.probability > 0.3 ? 'text-yellow-600' : 'text-green-600'}`}>
                          {(pred.probability * 100).toFixed(0)}%
                        </p>
                        <p className="text-xs text-gray-500 mt-1">{pred.type || 'Disruption risk'}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          )}
        </>
      ) : (
        /* Overview - All Cities */
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {Object.entries(allCityWeather).map(([city, data]) => {
            const hasAlert = data.temperature >= 42 || data.aqi >= 300 || data.rainfall >= 50;
            return (
              <div key={city} className={`card cursor-pointer hover:shadow-md transition-shadow ${hasAlert ? 'border-2 border-red-200' : ''}`}
                onClick={() => { setSelectedCity(city); setView('detail'); }}>
                <div className="flex items-center justify-between mb-3">
                  <h4 className="font-semibold">{city}</h4>
                  {hasAlert && <AlertTriangle className="text-red-500" size={18} />}
                </div>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-500 flex items-center gap-1"><ThermometerSun size={14} /> Temp</span>
                    <span className={`font-bold ${data.temperature >= 42 ? 'text-red-600' : ''}`}>{data.temperature}°C</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500 flex items-center gap-1"><Eye size={14} /> AQI</span>
                    <span className={`font-bold ${data.aqi >= 300 ? 'text-red-600' : ''}`}>{data.aqi}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500 flex items-center gap-1"><CloudRain size={14} /> Rain</span>
                    <span className={`font-bold ${data.rainfall >= 50 ? 'text-red-600' : ''}`}>{data.rainfall} mm</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500 flex items-center gap-1"><Wind size={14} /> Wind</span>
                    <span>{data.wind_speed} km/h</span>
                  </div>
                </div>
                {worker?.city === city && (
                  <div className="mt-2 pt-2 border-t border-gray-100">
                    <span className="badge-info text-xs">Your City</span>
                  </div>
                )}
              </div>
            );
          })}
          {Object.keys(allCityWeather).length === 0 && (
            <div className="col-span-full flex items-center justify-center h-64">
              <RefreshCw className="w-8 h-8 animate-spin text-primary-500" />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
