import React, { useEffect, useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import Sidebar from './components/layout/Sidebar'
import Topbar from './components/layout/Topbar'
import Dashboard from './pages/Dashboard'
import Boats from './pages/Boats'
import Alerts from './pages/Alerts'
import Analytics from './pages/Analytics'
import Telemetry from './pages/Telemetry'
import Login from './pages/Login'
import apiService from './services/api'

function AppContent() {
  const { i18n } = useTranslation()
  const { user, loading } = useAuth()
  const [theme, setTheme] = useState(
    localStorage.getItem('theme') || 'light'
  )
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [role, setRole] = useState(localStorage.getItem('role') || 'operator')

  // Persist theme
  useEffect(() => {
    localStorage.setItem('theme', theme)
    const root = document.documentElement
    if (theme === 'dark') {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }
  }, [theme])

  // Persist role
  useEffect(() => {
    localStorage.setItem('role', role)
  }, [role])

  // Connect to WebSocket for real-time updates
  useEffect(() => {
    const ws = apiService.connectWebSocket((data) => {
      // Handle real-time updates from WebSocket
      console.log('Real-time update:', data)
      // TODO: Update state with real-time data
    })

    return () => {
      if (ws) ws.close()
    }
  }, [])

  // Start mock feed for demo
  useEffect(() => {
    import('./services/mockFeed').then(mockFeed => {
      mockFeed.default.start()
    })
  }, [])

  const toggleTheme = () => {
    setTheme(theme === 'light' ? 'dark' : 'light')
  }

  const toggleRole = () => {
    setRole(role === 'operator' ? 'manager' : 'operator')
  }

  if (loading) {
    return <div>Loading...</div>
  }

  return (
    <div className={`h-screen flex ${theme === 'dark' ? 'dark' : ''}`}>
      <Sidebar
        isOpen={sidebarOpen}
        role={role}
        onToggleRole={toggleRole}
      />
      <div className="flex-1 flex flex-col bg-white dark:bg-slate-900 text-gray-900 dark:text-gray-100">
        <Topbar
          onMenuClick={() => setSidebarOpen(!sidebarOpen)}
          theme={theme}
          onThemeToggle={toggleTheme}
        />
        <div className="flex-1 overflow-auto">
          <Routes>
            <Route path="/" element={<Dashboard role={role} />} />
            <Route path="/boats" element={<Boats />} />
            <Route path="/alerts" element={<Alerts />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/telemetry" element={<Telemetry />} />

            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </div>
      </div>
    </div>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <Router>
        <AppContent />
      </Router>
    </AuthProvider>
  )
}
