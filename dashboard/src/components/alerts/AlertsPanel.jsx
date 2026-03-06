import React, { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import api from '../../services/api'
import { publish, subscribe } from '../../services/eventBus'

const severities = ['critical', 'high', 'medium', 'low']

export default function AlertsPanel() {
  const { t } = useTranslation()
  const [alerts, setAlerts] = useState([])
  const [filters, setFilters] = useState({ severity: new Set(severities), from: null, to: null })
  const [ws, setWs] = useState(null)

  useEffect(() => {
    // Fetch initial alerts data
    const fetchAlerts = async () => {
      try {
        const alertsData = await api.getAlerts()
        setAlerts(alertsData)
      } catch (error) {
        console.error('Failed to fetch alerts:', error)
      }
    }

    fetchAlerts()

    // Connect to WebSocket for real-time updates
    const websocket = api.connectWebSocket((data) => {
      if (data.alerts) setAlerts(data.alerts)
    })
    setWs(websocket)

    return () => {
      if (websocket) websocket.close()
    }
  }, [])

  const filtered = useMemo(() => {
    return alerts.filter((a) => {
      if (!filters.severity.has(a.severity)) return false
      if (filters.from && new Date(a.time) < new Date(filters.from)) return false
      if (filters.to && new Date(a.time) > new Date(filters.to)) return false
      return true
    })
  }, [alerts, filters])

  const toggleSeverity = (s) => {
    setFilters((prev) => {
      const next = new Set(prev.severity)
      if (next.has(s)) next.delete(s)
      else next.add(s)
      return { ...prev, severity: next }
    })
  }

  const onClickAlert = (alert) => {
    publish('alert:clicked', alert)
  }

  return (
    <div className="bg-white dark:bg-slate-800 rounded-lg p-4 shadow-sm border border-gray-100 dark:border-slate-700 h-full flex flex-col">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold text-gray-900 dark:text-white">{t('alertsPanel')}</h3>
        <div className="flex items-center gap-2">
          {severities.map((s) => (
            <button
              key={s}
              onClick={() => toggleSeverity(s)}
              className={`px-2 py-1 rounded text-sm border ${filters.severity.has(s) ? 'bg-slate-100 dark:bg-slate-700' : 'bg-transparent'}`}
            >
              {t(s)}
            </button>
          ))}
        </div>
      </div>

      <div className="flex-1 overflow-auto">
        {filtered.length === 0 && <p className="text-sm text-gray-500">{t('noData')}</p>}
        <ul className="space-y-2">
          {filtered.map((a) => (
            <li key={a.id} className="p-3 rounded border border-gray-100 dark:border-slate-700 hover:bg-gray-50 dark:hover:bg-slate-700 cursor-pointer" onClick={() => onClickAlert(a)} tabIndex={0}>
              <div className="flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-2">
                    <span className={`px-2 py-1 rounded text-xs font-semibold ${a.severity === 'critical' ? 'bg-red-100 text-red-700' : a.severity === 'high' ? 'bg-orange-100 text-orange-700' : a.severity === 'medium' ? 'bg-yellow-100 text-yellow-700' : 'bg-green-100 text-green-700'}`}>{t(a.severity)}</span>
                    <strong className="text-sm">{a.boat_name}</strong>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-300 mt-1">{a.message}</p>
                </div>
                <div className="text-sm text-gray-500">{new Date(a.time).toLocaleString()}</div>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
