// src/services/mockFeed.js
import boatsData from '../data/boats.json'
import alertsData from '../data/alerts.json'

class MockFeedService {
  constructor() {
    this.boats = JSON.parse(JSON.stringify(boatsData))
    this.alerts = JSON.parse(JSON.stringify(alertsData))
    this.subscribers = []
    this.isRunning = false
    this.isActive = true
    this.updateInterval = null
  }

  subscribe(callback) {
    this.subscribers.push(callback)
    // immediately send a snapshot so subscribers get initial state
    try {
      callback({
        type: 'init',
        boats: JSON.parse(JSON.stringify(this.boats)),
        alerts: JSON.parse(JSON.stringify(this.alerts)),
        timestamp: new Date().toISOString()
      })
    } catch (e) { /* swallow subscriber errors */ }

    return () => {
      this.subscribers = this.subscribers.filter(cb => cb !== callback)
    }
  }

  notifySubscribers(data) {
    this.subscribers.forEach(cb => {
      try { cb(data) } catch (e) { console.warn('mockFeed subscriber error', e) }
    })
  }

  start(intervalMs = 15000) {
    if (this.isRunning) return
    this.isRunning = true
    this.updateInterval = setInterval(() => {
      if (this.isActive) this.generateRandomUpdate()
    }, intervalMs)
  }

  stop() {
    this.isRunning = false
    if (this.updateInterval) clearInterval(this.updateInterval)
  }

  setActive(active) {
    this.isActive = !!active
  }

  generateRandomUpdate() {
    const actions = ['location', 'status', 'alert', 'speed']
    const action = actions[Math.floor(Math.random() * actions.length)]
    const boatIndex = Math.floor(Math.random() * this.boats.length)
    const boat = this.boats[boatIndex]

    switch (action) {
      case 'location':
        boat.lat += (Math.random() - 0.5) * 0.01
        boat.lon += (Math.random() - 0.5) * 0.01
        boat.last_seen = new Date().toISOString()
        break

      case 'status':
        const statuses = ['online', 'idle', 'alert', 'offline']
        boat.status = statuses[Math.floor(Math.random() * statuses.length)]
        boat.last_seen = new Date().toISOString()
        break

      case 'speed':
        boat.speed_kn = Math.max(0, boat.speed_kn + (Math.random() - 0.5) * 4)
        boat.last_seen = new Date().toISOString()
        break

      case 'alert':
        const severity = ['critical', 'high', 'medium', 'low'][
          Math.floor(Math.random() * 4)
        ]
        const messages = {
          critical: [
            'Navigation system failure',
            'Hull pressure anomaly',
            'Vessel offline warning',
            'Engine critical failure'
          ],
          high: [
            'Engine temperature high',
            'GPS signal lost',
            'Propeller vibration detected',
            'Radar malfunction'
          ],
          medium: [
            'Battery voltage dropping',
            'Water ingress detected',
            'Engine coolant temperature warning',
            'Fuel consumption anomaly'
          ],
          low: [
            'Software update available',
            'Routine maintenance due',
            'Chart update recommended',
            'Speed log offline'
          ]
        }

        const messageList = messages[severity]
        const message = messageList[Math.floor(Math.random() * messageList.length)]

        const newAlert = {
          id: `a-${Date.now()}`,
          boat_id: boat.id,
          boat_name: boat.name,
          severity,
          message,
          time: new Date().toISOString()
        }

        this.alerts.unshift(newAlert)
        if (this.alerts.length > 50) this.alerts.pop()

        if (!boat.alerts) boat.alerts = []
        boat.alerts.unshift(newAlert)
        if (boat.alerts.length > 3) boat.alerts.pop()

        break
    }

    this.notifySubscribers({
      type: action,
      boats: this.boats,
      alerts: this.alerts,
      updatedBoatId: boat.id,
      timestamp: new Date().toISOString()
    })
  }

  // ------------------------
  // helpers for telemetry injection
  // ------------------------

  /**
   * Push a sensor object as an alert with meta.sensor.
   * sensorObj: raw sensor JSON (e.g. { ts: 12345, bmp_temp_c: 24.1, bmp_pressure_hpa: 1012, ... })
   * opts: { boat_id, boat_name, device_id }
   */
  pushSensorAlert(sensorObj = {}, opts = {}) {
    const { boat_id = 'boat-001', boat_name = null, device_id = 'unknown' } = opts
    const boat = this.boats.find(b => b.id === boat_id) || this.boats[0] || { id: boat_id, name: boat_name || boat_id, alerts: [] }

    const alert = {
      id: `a-${Date.now()}`,
      boat_id: boat.id,
      boat_name: boat.name || boat_name || boat.id,
      severity: 'low',
      message: `Sensor reading from device ${device_id}`,
      time: new Date().toISOString(),
      meta: {
        device_id,
        sensor: sensorObj
      }
    }

    // store
    this.alerts.unshift(alert)
    if (this.alerts.length > 200) this.alerts.pop()

    if (!boat.alerts) boat.alerts = []
    boat.alerts.unshift(alert)
    if (boat.alerts.length > 5) boat.alerts.pop()

    // notify subscribers with the same shape your app expects
    this.notifySubscribers({
      type: 'alert',
      alert,
      alerts: this.alerts,
      boats: this.boats,
      updatedBoatId: boat.id,
      timestamp: new Date().toISOString()
    })

    return alert
  }

  /**
   * Push raw sensor data (non-alert). Useful for telemetry page which also listens for `sensor` payloads.
   * sensorObj: raw sensor JSON
   * opts: { boat_id, device_id }
   */
  pushSensorData(sensorObj = {}, opts = {}) {
    const { boat_id = null, device_id = 'unknown' } = opts

    const payload = {
      type: 'sensor',
      sensor: sensorObj,
      boat_id,
      device_id,
      timestamp: new Date().toISOString()
    }

    this.notifySubscribers(payload)
    return payload
  }

  /**
   * add a full alert object (if you have it prepared)
   */
  addAlert(alertObj = {}) {
    const alert = { id: alertObj.id || `a-${Date.now()}`, time: alertObj.time || new Date().toISOString(), ...alertObj }
    this.alerts.unshift(alert)
    if (this.alerts.length > 200) this.alerts.pop()

    const boat = this.boats.find(b => b.id === alert.boat_id)
    if (boat) {
      if (!boat.alerts) boat.alerts = []
      boat.alerts.unshift(alert)
      if (boat.alerts.length > 5) boat.alerts.pop()
    }

    this.notifySubscribers({ type: 'alert', alert, alerts: this.alerts, boats: this.boats, updatedBoatId: alert.boat_id, timestamp: new Date().toISOString() })
    return alert
  }

  // ------------------------
  // existing getters
  // ------------------------

  getBoats() {
    return JSON.parse(JSON.stringify(this.boats))
  }

  getAlerts() {
    return JSON.parse(JSON.stringify(this.alerts))
  }

  // dev helper
  clear() {
    this.boats = JSON.parse(JSON.stringify(boatsData))
    this.alerts = JSON.parse(JSON.stringify(alertsData))
    this.notifySubscribers({ type: 'reset', boats: this.getBoats(), alerts: this.getAlerts(), timestamp: new Date().toISOString() })
  }
}

export default new MockFeedService()
