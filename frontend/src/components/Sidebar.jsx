import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  LayoutDashboard, User, Shield, FileText, CloudRain,
  BarChart3, AlertTriangle, LogOut, ChevronLeft, ChevronRight, Zap
} from 'lucide-react';

const menuItems = [
  { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { path: '/profile', icon: User, label: 'My Profile' },
  { path: '/policies', icon: Shield, label: 'Policies' },
  { path: '/claims', icon: FileText, label: 'Claims' },
  { path: '/weather', icon: CloudRain, label: 'Weather Monitor' },
  { path: '/analytics', icon: BarChart3, label: 'Analytics' },
  { path: '/fraud', icon: AlertTriangle, label: 'Fraud Center' },
];

export default function Sidebar({ worker, onLogout, isOpen, onToggle }) {
  const location = useLocation();

  return (
    <aside className={`fixed left-0 top-0 h-full bg-white border-r border-gray-200 shadow-sm z-40 transition-all duration-300 ${isOpen ? 'w-64' : 'w-20'}`}>
      {/* Logo */}
      <div className="flex items-center justify-between p-4 border-b border-gray-100">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
            <Zap className="w-6 h-6 text-white" />
          </div>
          {isOpen && (
            <div>
              <h1 className="font-bold text-lg text-gray-900">GigShield</h1>
              <p className="text-xs text-gray-500">AI Insurance</p>
            </div>
          )}
        </div>
        <button onClick={onToggle} className="text-gray-400 hover:text-gray-600">
          {isOpen ? <ChevronLeft size={18} /> : <ChevronRight size={18} />}
        </button>
      </div>

      {/* Menu */}
      <nav className="p-3 space-y-1">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-200
                ${isActive
                  ? 'bg-primary-50 text-primary-700 font-medium'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`}
            >
              <Icon size={20} className={isActive ? 'text-primary-600' : ''} />
              {isOpen && <span className="text-sm">{item.label}</span>}
            </Link>
          );
        })}
      </nav>

      {/* Worker Info */}
      {worker && (
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-100">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-full bg-primary-100 flex items-center justify-center">
              <span className="text-primary-700 font-semibold text-sm">
                {worker.full_name?.charAt(0) || 'W'}
              </span>
            </div>
            {isOpen && (
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-900 truncate">{worker.full_name}</p>
                <p className="text-xs text-gray-500">{worker.platform} • {worker.city}</p>
              </div>
            )}
            {isOpen && (
              <button onClick={onLogout} className="text-gray-400 hover:text-danger-500" title="Logout">
                <LogOut size={18} />
              </button>
            )}
          </div>
        </div>
      )}
    </aside>
  );
}
