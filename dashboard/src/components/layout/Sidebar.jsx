import React from 'react'
import { useTranslation } from 'react-i18next'
import { Link, useLocation } from 'react-router-dom'
import { Menu, X, Settings, LogOut, BarChart3, Ship, AlertTriangle, TrendingUp, Home } from 'lucide-react'
import { useAuth } from '../../contexts/AuthContext'

export default function Sidebar({ isOpen, role, onToggleRole }) {
  const { t } = useTranslation()
  const location = useLocation()
  const { logout } = useAuth()

  const navItems = [
    { key: 'dashboard', icon: Home, path: '/' },
    { key: 'boats', icon: Ship, path: '/boats' },
    { key: 'alerts', icon: AlertTriangle, path: '/alerts' },
    // telemetry added here
    { key: 'telemetry', icon: BarChart3, path: '/telemetry' },
    { key: 'analytics', icon: TrendingUp, path: '/analytics' },
  ]

  return (
    <aside
      className={`${
        isOpen ? 'w-64' : 'w-20'
      } bg-slate-800 text-white transition-all duration-300 ease-in-out flex flex-col overflow-y-auto`}
    >
      {/* Logo */}
      <div className="p-4 border-b border-slate-700 flex items-center justify-center">
        <span className="text-2xl">🌊</span>
        {isOpen && <span className="ml-2 font-bold text-lg">CIAC Monitor</span>}
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => {
          const IconComponent = item.icon
          const isActive = location.pathname === item.path
          return (
            <Link
              key={item.key}
              to={item.path}
              className={`flex items-center px-3 py-2 rounded-lg transition-colors ${
                isActive ? 'bg-slate-700' : 'hover:bg-slate-700'
              }`}
            >
              <IconComponent size={20} />
              {isOpen && <span className="ml-3">{t(item.key)}</span>}
            </Link>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="border-t border-slate-700 p-4 space-y-2">
        <button
          onClick={onToggleRole}
          className="w-full flex items-center px-3 py-2 rounded-lg hover:bg-slate-700 transition-colors text-sm"
        >
          <Settings size={20} />
          {isOpen && (
            <span className="ml-3">{t(`role${role.charAt(0).toUpperCase() + role.slice(1)}`)}</span>
          )}
        </button>
        <button
          onClick={logout}
          className="w-full flex items-center px-3 py-2 rounded-lg hover:bg-slate-700 transition-colors text-sm"
        >
          <LogOut size={20} />
          {isOpen && <span className="ml-3">{t('logout')}</span>}
        </button>
      </div>
    </aside>
  )
}
