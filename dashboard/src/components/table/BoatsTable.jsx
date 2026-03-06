import React, { useEffect, useMemo, useState } from 'react'
import api from '../../services/api'
import { useTranslation } from 'react-i18next'

function formatLatLon(lat, lon) {
  return `${lat.toFixed(4)}, ${lon.toFixed(4)}`
}

export default function BoatsTable() {
  const { t } = useTranslation()
  const [boats, setBoats] = useState([])
  const [query, setQuery] = useState('')
  const [sort, setSort] = useState({ key: 'name', dir: 'asc' })
  const [page, setPage] = useState(1)
  const pageSize = 5
  const [ws, setWs] = useState(null)

  useEffect(() => {
    // Fetch initial boats data
    const fetchBoats = async () => {
      try {
        const boatsData = await api.getBoats()
        setBoats(boatsData)
      } catch (error) {
        console.error('Failed to fetch boats:', error)
      }
    }

    fetchBoats()

    // Connect to WebSocket for real-time updates
    const websocket = api.connectWebSocket((data) => {
      if (data.boats) setBoats(data.boats)
    })
    setWs(websocket)

    return () => {
      if (websocket) websocket.close()
    }
  }, [])

  const filtered = useMemo(() => {
    let out = boats
    if (query) {
      const q = query.toLowerCase()
      out = out.filter((b) => b.name.toLowerCase().includes(q) || b.id.toLowerCase().includes(q))
    }
    out = out.sort((a, b) => {
      const A = a[sort.key]
      const B = b[sort.key]
      if (A == null) return 1
      if (B == null) return -1
      if (A < B) return sort.dir === 'asc' ? -1 : 1
      if (A > B) return sort.dir === 'asc' ? 1 : -1
      return 0
    })
    return out
  }, [boats, query, sort])

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize))
  const pageItems = filtered.slice((page - 1) * pageSize, page * pageSize)

  function toggleSort(key) {
    setSort((s) => ({ key, dir: s.key === key && s.dir === 'asc' ? 'desc' : 'asc' }))
  }

  return (
    <div className="bg-white dark:bg-slate-800 rounded-lg p-4 shadow-sm border border-gray-100 dark:border-slate-700">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold text-gray-900 dark:text-white">{t('boatsTable')}</h3>
        <div className="flex items-center gap-2">
          <input placeholder={t('search')} value={query} onChange={(e) => setQuery(e.target.value)} className="px-3 py-1 rounded bg-gray-100 dark:bg-slate-700 border border-gray-200 dark:border-slate-600" />
        </div>
      </div>

      <div className="overflow-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-gray-500 dark:text-gray-300">
              <th onClick={() => toggleSort('id')} className="cursor-pointer px-3 py-2">{t('id')}</th>
              <th onClick={() => toggleSort('name')} className="cursor-pointer px-3 py-2">{t('name')}</th>
              <th onClick={() => toggleSort('status')} className="cursor-pointer px-3 py-2">{t('status')}</th>
              <th onClick={() => toggleSort('last_seen')} className="cursor-pointer px-3 py-2">{t('lastSeen')}</th>
              <th onClick={() => toggleSort('speed_kn')} className="cursor-pointer px-3 py-2">{t('speed')}</th>
              <th className="px-3 py-2">{t('location')}</th>
              <th className="px-3 py-2">{t('alertsCount')}</th>
            </tr>
          </thead>
          <tbody>
            {pageItems.map((b) => (
              <tr key={b.id} className="border-t border-gray-100 dark:border-slate-700">
                <td className="px-3 py-2">{b.id}</td>
                <td className="px-3 py-2">{b.name}</td>
                <td className="px-3 py-2"><span className={`px-2 py-1 rounded text-xs ${b.status === 'online' ? 'bg-green-100 text-green-800' : b.status === 'idle' ? 'bg-yellow-100 text-yellow-800' : b.status === 'alert' ? 'bg-red-100 text-red-800' : 'bg-slate-100 text-slate-800'}`}>{t(b.status)}</span></td>
                <td className="px-3 py-2">{new Date(b.last_seen).toLocaleString()}</td>
                <td className="px-3 py-2">{b.speed_kn}</td>
                <td className="px-3 py-2">{formatLatLon(b.lat, b.lon)}</td>
                <td className="px-3 py-2">{(b.alerts || []).length}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between mt-3">
        <div className="text-sm text-gray-500">{t('pagination', { page, total: totalPages })}</div>
        <div className="flex items-center gap-2">
          <button disabled={page <= 1} onClick={() => setPage((p) => Math.max(1, p - 1))} className="px-3 py-1 rounded bg-gray-100 dark:bg-slate-700">{t('prev')}</button>
          <button disabled={page >= totalPages} onClick={() => setPage((p) => Math.min(totalPages, p + 1))} className="px-3 py-1 rounded bg-gray-100 dark:bg-slate-700">{t('next')}</button>
        </div>
      </div>
    </div>
  )
}
