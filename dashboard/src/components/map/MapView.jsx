import React, { useEffect, useRef, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import api from '../../services/api'
import { subscribe } from '../../services/eventBus'

// Simple colored marker via divIcon
function createBoatIcon(status) {
  const color = status === 'online' ? '#10b981' : status === 'idle' ? '#f59e0b' : status === 'alert' ? '#ef4444' : '#94a3b8'
  const html = `<div style="display:flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:18px;background:${color};box-shadow:0 2px 6px rgba(0,0,0,0.3);color:white;font-weight:700;font-size:12px">⛵</div>`
  return L.divIcon({ html, className: '' , iconSize: [36,36], iconAnchor: [18,18]})
}

function FlyTo({ position }) {
  const map = useMap()
  useEffect(() => {
    if (position && Array.isArray(position) && position.length === 2) {
      // keep zoom stable if already zoomed in
      const currentZoom = map.getZoom()
      const targetZoom = currentZoom < 8 ? 8 : currentZoom
      map.flyTo(position, targetZoom, { animate: true, duration: 1.2 })
    }
  }, [position, map])
  return null
}

export default function MapView() {
  const [boats, setBoats] = useState([])
  const [selectedPos, setSelectedPos] = useState(null)
  const mapRef = useRef(null)
  const markersRef = useRef({}) // store leaflet marker instances by id
  const wsRef = useRef(null)

  useEffect(() => {
    let mounted = true
    const fetchBoats = async () => {
      try {
        const boatsData = await api.getBoats()
        if (!mounted) return
        // ensure lat/lon are numbers
        const normalized = boatsData.map(b => ({ ...b, lat: Number(b.lat), lon: Number(b.lon) }))
        setBoats(normalized)
        console.log('[MapView] initial boats loaded:', normalized.length)
      } catch (error) {
        console.error('Failed to fetch boats:', error)
      }
    }
    fetchBoats()

    // Connect WebSocket for real-time updates (if you have one)
    try {
      const websocket = api.connectWebSocket((data) => {
        // put guard to ensure data shape expected
        if (data && data.boats) {
          const normalized = data.boats.map(b => ({ ...b, lat: Number(b.lat), lon: Number(b.lon) }))
          setBoats(normalized)
          console.log('[MapView] websocket update boats count:', normalized.length)
        }
      })
      wsRef.current = websocket
    } catch (err) {
      console.warn('WebSocket connection failed:', err)
      wsRef.current = null
    }

    return () => {
      mounted = false
      if (wsRef.current && wsRef.current.close) wsRef.current.close()
    }
  }, [])

  // subscribe to alert clicks and open popup / fly-to
  useEffect(() => {
    const unsubClick = subscribe('alert:clicked', (alert) => {
      const boat = boats.find((b) => b.id === alert.boat_id)
      if (boat) {
        const pos = [Number(boat.lat), Number(boat.lon)]
        setSelectedPos(pos)
        const mk = markersRef.current[boat.id]
        // Marker stored is the leaflet marker instance; try openPopup if possible
        if (mk && typeof mk.openPopup === 'function') {
          mk.openPopup()
        } else if (mk && mk._popup && typeof mk._popup.openOn === 'function') {
          // fallback
          mk._popup.openOn(mapRef.current)
        }
      }
    })
    return () => unsubClick()
  }, [boats])

  // Fit map bounds whenever boats change (so offshore markers are visible)
  useEffect(() => {
    if (!mapRef.current || !boats || boats.length === 0) return
    const coords = boats
      .filter(b => Number.isFinite(Number(b.lat)) && Number.isFinite(Number(b.lon)))
      .map(b => [Number(b.lat), Number(b.lon)])
    if (coords.length === 0) return
    try {
      const leafletMap = mapRef.current
      const bounds = L.latLngBounds(coords)
      // if bounds is tiny (single point) expand it a bit
      if (bounds.isValid()) {
        leafletMap.fitBounds(bounds.pad(0.25), { animate: true, duration: 0.8 })
      }
    } catch (err) {
      console.warn('fitBounds failed', err)
    }
  }, [boats])

  // Helper to grab underlying leaflet marker object from react-leaflet marker ref
  const captureMarkerRef = (id) => (marker) => {
    // react-leaflet v3 exposes leafletElement on ref.current for class components.
    // For function callback ref we may receive the leaflet marker instance directly.
    if (!marker) {
      delete markersRef.current[id]
      return
    }
    // if marker has getLatLng it's a leaflet marker instance
    if (marker.getLatLng) {
      markersRef.current[id] = marker
      return
    }
    // sometimes react-leaflet wraps it; try accessing .leafletElement or .leafletObject
    if (marker.leafletElement) {
      markersRef.current[id] = marker.leafletElement
      return
    }
    if (marker._leaflet_id) {
      markersRef.current[id] = marker
      return
    }
    // last resort: store marker as-is
    markersRef.current[id] = marker
  }

  return (
    <div className="rounded-lg overflow-hidden border border-gray-100 dark:border-slate-700 bg-white dark:bg-slate-800 p-0 h-[620px]">
      <MapContainer
        center={[19.082, 72.88]}
        zoom={6}
        style={{ height: '100%', width: '100%' }}
        whenCreated={(map) => (mapRef.current = map)}
      >
        <TileLayer attribution='© OpenStreetMap contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />

        {boats.map((b) => {
          const lat = Number(b.lat)
          const lon = Number(b.lon)
          if (!Number.isFinite(lat) || !Number.isFinite(lon)) return null
          return (
            <Marker
              key={b.id}
              position={[lat, lon]}
              icon={createBoatIcon(b.status)}
              // use callback ref to capture the underlying leaflet marker instance
              ref={captureMarkerRef(b.id)}
            >
              <Popup>
                <div className="w-64">
                  <h4 className="font-bold">{b.name}</h4>
                  <p className="text-sm">ID: {b.id}</p>
                  <p className="text-sm">Status: {b.status}</p>
                  <p className="text-sm">Speed: {b.speed_kn} kn</p>
                  <p className="text-sm">Last: {new Date(b.last_seen).toLocaleString()}</p>
                  {b.alerts && b.alerts.length > 0 && (
                    <div className="mt-2">
                      <strong>Alerts</strong>
                      <ul className="text-sm list-disc ml-4">
                        {b.alerts.map((a) => (
                          <li key={a.id}>{a.message} <span className="text-xs text-gray-500">({new Date(a.time).toLocaleTimeString()})</span></li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </Popup>
            </Marker>
          )
        })}

        {selectedPos && <FlyTo position={selectedPos} />}
      </MapContainer>
    </div>
  )
}
