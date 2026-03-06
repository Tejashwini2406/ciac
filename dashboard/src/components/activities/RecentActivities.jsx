import React, { useEffect, useState } from 'react'
import api from '../../services/api'
import { useTranslation } from 'react-i18next'

export default function RecentActivities() {
  const { t } = useTranslation()
  const [alerts, setAlerts] = useState([])
  const [ws, setWs] = useState(null)

  useEffect(() => {
    // Fetch initial alerts data
    const fetchAlerts = async () => {
      try {
        const alertsData = await api.getAlerts(20) // Limit to 20
        setAlerts(alertsData.slice(0, 20))
      } catch (error) {
        console.error('Failed to fetch alerts:', error)
      }
    }

    fetchAlerts()

    // Connect to WebSocket for real-time updates
    const websocket = api.connectWebSocket((data) => {
      if (data.alerts) setAlerts(data.alerts.slice(0, 20))
    })
    setWs(websocket)

    return () => {
      if (websocket) websocket.close()
    }
  }, [])

  return (
    <div className="bg-white dark:bg-slate-800 rounded-lg p-4 shadow-sm border border-gray-100 dark:border-slate-700 h-full">
      <h3 className="font-semibold text-gray-900 dark:text-white mb-3">{t('recentActivities')}</h3>
      <div className="overflow-auto h-[240px]">
        <ul className="space-y-2">
          {alerts.map((a) => (
            <li key={a.id} className="text-sm text-gray-700 dark:text-gray-200">
              <div className="flex justify-between">
                <div>
                  <strong>{a.boat_name}</strong> — {a.message}
                </div>
                <div className="text-xs text-gray-500">{new Date(a.time).toLocaleString()}</div>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
