import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import Onboarding from './pages/Onboarding';
import WorkerProfile from './pages/WorkerProfile';
import PolicyManager from './pages/PolicyManager';
import ClaimsPage from './pages/ClaimsPage';
import WeatherMonitor from './pages/WeatherMonitor';
import AnalyticsDashboard from './pages/AnalyticsDashboard';
import FraudCenter from './pages/FraudCenter';
import LandingPage from './pages/LandingPage';

function App() {
  const [currentWorker, setCurrentWorker] = useState(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem('gigshield_worker');
    const token = localStorage.getItem('gigshield_token');
    if (stored && token) {
      setCurrentWorker(JSON.parse(stored));
      setIsAuthenticated(true);
    }
  }, []);

  const handleLogin = (worker, token) => {
    localStorage.setItem('gigshield_worker', JSON.stringify(worker));
    localStorage.setItem('gigshield_token', token);
    setCurrentWorker(worker);
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    localStorage.removeItem('gigshield_worker');
    localStorage.removeItem('gigshield_token');
    setCurrentWorker(null);
    setIsAuthenticated(false);
  };

  // Landing page when not authenticated
  if (!isAuthenticated) {
    return (
      <>
        <Toaster position="top-right" />
        <Router>
          <Routes>
            <Route path="/onboard" element={<Onboarding onLogin={handleLogin} />} />
            <Route path="*" element={<LandingPage onLogin={handleLogin} />} />
          </Routes>
        </Router>
      </>
    );
  }

  return (
    <>
      <Toaster position="top-right" />
      <Router>
        <div className="flex h-screen bg-gray-50">
          <Sidebar
            worker={currentWorker}
            onLogout={handleLogout}
            isOpen={sidebarOpen}
            onToggle={() => setSidebarOpen(!sidebarOpen)}
          />
          <main className={`flex-1 overflow-y-auto transition-all duration-300 ${sidebarOpen ? 'ml-64' : 'ml-20'}`}>
            <div className="p-6 max-w-7xl mx-auto">
              <Routes>
                <Route path="/" element={<Dashboard worker={currentWorker} />} />
                <Route path="/profile" element={<WorkerProfile worker={currentWorker} setWorker={setCurrentWorker} />} />
                <Route path="/policies" element={<PolicyManager worker={currentWorker} />} />
                <Route path="/claims" element={<ClaimsPage worker={currentWorker} />} />
                <Route path="/weather" element={<WeatherMonitor worker={currentWorker} />} />
                <Route path="/analytics" element={<AnalyticsDashboard />} />
                <Route path="/fraud" element={<FraudCenter />} />
                <Route path="*" element={<Navigate to="/" />} />
              </Routes>
            </div>
          </main>
        </div>
      </Router>
    </>
  );
}

export default App;
