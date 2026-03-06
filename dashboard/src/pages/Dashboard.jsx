import React, { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import KPICard from '../components/ui/KPICard'
import DonutChart from '../components/charts/DonutChart'
import AlertsPanel from '../components/alerts/AlertsPanel'
import MapView from '../components/map/MapView'
import BoatsTable from '../components/table/BoatsTable'
import { Users, Zap, AlertTriangle, Ship } from 'lucide-react'
import api from '../services/api'

export default function Dashboard() {
  const { t } = useTranslation()
  const [boats, setBoats] = useState([])
  const [alerts, setAlerts] = useState([])
  const [ws, setWs] = useState(null)

  useEffect(() => {
    // Fetch initial data
    const fetchData = async () => {
      try {
        const [boatsData, alertsData] = await Promise.all([
          api.getBoats(),
          api.getAlerts()
        ])
        setBoats(boatsData)
        setAlerts(alertsData)
      } catch (error) {
        console.error('Failed to fetch initial data:', error)
      }
    }

    fetchData()

    // Connect to WebSocket for real-time updates
    const websocket = api.connectWebSocket((data) => {
      if (data.boats) setBoats(data.boats)
      if (data.alerts) setAlerts(data.alerts)
    })
    setWs(websocket)

    return () => {
      if (websocket) websocket.close()
    }
  }, [])

  const kpis = {
    totalUsers: 4 + boats.length,
    realtimeAlerts: alerts.filter(a => ['critical','high'].includes(a.severity)).length,
    boatsOnline: boats.filter(b => b.status === 'online').length,
  }

  const alertsBySeverity = {
    critical: alerts.filter(a => a.severity === 'critical').length,
    high: alerts.filter(a => a.severity === 'high').length,
    medium: alerts.filter(a => a.severity === 'medium').length,
    low: alerts.filter(a => a.severity === 'low').length,
  }

  return (
    <div className="p-6">
      <div className="flex items-start gap-6 mb-6">
        <div className="grid grid-cols-3 gap-4 flex-1">
          <KPICard label={t('kpiTotalUsers')} value={kpis.totalUsers} icon={Users} />
          <KPICard label={t('kpiRealTimeAlerts')} value={kpis.realtimeAlerts} icon={AlertTriangle} />
          <KPICard label={t('kpiBoatsOnline')} value={kpis.boatsOnline} icon={Ship} />
        </div>
      </div>



      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-2">
          <MapView />
        </div>
        <div className="space-y-4">
          <AlertsPanel />
        </div>
      </div>

      <div className="mt-6">
        <BoatsTable />
      </div>
    </div>
  )
}
