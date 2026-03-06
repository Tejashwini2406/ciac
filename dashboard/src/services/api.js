// src/services/api.js
// Unified ApiService: talks to real backend when available, falls back to mockFeed
import mockFeed from './mockFeed' // <-- adjust path only if your mock file lives elsewhere

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true' || false

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL
    this.token = localStorage.getItem('token')
    this._usingMock = USE_MOCK
  }

  // allow toggling mock at runtime (helpful while debugging)
  setUseMock(v) {
    this._usingMock = !!v
  }

  setToken(token) {
    this.token = token
    if (token) localStorage.setItem('token', token)
    else localStorage.removeItem('token')
  }

  getHeaders() {
    const headers = { 'Content-Type': 'application/json' }
    if (this.token) headers['Authorization'] = `Bearer ${this.token}`
    return headers
  }

  async request(endpoint, options = {}) {
    // If forced to use mock, return mock data immediately
    if (this._usingMock) {
      return this._getMockData(endpoint)
    }

    const url = `${this.baseURL}${endpoint}`
    const config = {
      headers: this.getHeaders(),
      ...options
    }

    try {
      const response = await fetch(url, config)
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      return await response.json()
    } catch (error) {
      console.error(`API request failed: ${endpoint}`, error)
      // fallback to mock data (non-throwing)
      return this._getMockData(endpoint)
    }
  }

  _getMockData(endpoint) {
    // keep this synchronous-returning-Promise shape
    if (endpoint === '/boats') return Promise.resolve(mockFeed.getBoats())
    if (endpoint.startsWith('/alerts')) return Promise.resolve(mockFeed.getAlerts())
    if (endpoint === '/auth/login')
      return Promise.resolve({ token: 'mock-token', user: { username: 'demo', role: 'operator' } })
    if (endpoint === '/auth/me') return Promise.resolve({ username: 'demo', role: 'operator' })
    return Promise.resolve([])
  }

  // Authentication helpers (use request to allow mock fallback)
  async login(username, password) {
    const response = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password })
    })
    if (response && response.token) this.setToken(response.token)
    return response
  }

  async getCurrentUser() {
    return await this.request('/auth/me')
  }

  // Boats / alerts
  async getBoats() {
    return await this.request('/boats')
  }

  async getAlerts(limit = 50, offset = 0) {
    // if backend, endpoint handles limit/offset, else mock feed returns array
    const res = await this.request(`/alerts?limit=${limit}&offset=${offset}`)
    // ensure consistent shape if mock returns arr
    return Array.isArray(res) ? res.slice(offset, offset + limit) : res
  }

  async acknowledgeAlert(alertId, notes = null, ackType = 'manual') {
    return await this.request('/acknowledge', {
      method: 'POST',
      body: JSON.stringify({ alert_id: alertId, notes, ack_type: ackType })
    })
  }

  // connectWebSocket: returns a WebSocket-like handle with a synchronous return value.
  // Put this method inside your ApiService class in src/services/api.js
  // It implements: singleton WS, limited retries with backoff, delayed mock fallback.
  connectWebSocket(onMessage) {
    // ensure singleton behavior per ApiService instance
    if (!this._wsState) {
      this._wsState = {
        ws: null,
        subscribers: new Set(),
        handleCount: 0,
        fallbackUnsub: null,
        trying: false,
        closed: false,
      }
    }

    const S = this._wsState
    // add subscriber
    S.subscribers.add(onMessage)

    // expose a handle that subscribers can call .close() on to remove themselves
    const localHandle = {
      close: () => {
        S.subscribers.delete(onMessage)
        // if no subscribers remain, close underlying ws
        if (S.subscribers.size === 0 && S.ws) {
          try { S.ws.close() } catch (e) {}
          S.ws = null
          // stop mock fallback if any
          if (S.fallbackUnsub) { S.fallbackUnsub(); S.fallbackUnsub = null }
        }
      }
    }

    // if already connected or trying, just return handle
    if (S.ws && S.ws.readyState === WebSocket.OPEN) {
      return localHandle
    }
    if (S.trying) {
      return localHandle
    }

    // start connection attempts
    S.trying = true
    S.closed = false
    let attempts = 0
    const maxAttempts = 5
    const baseDelay = 300 // ms

    const startMockFallback = () => {
      if (S.fallbackUnsub) return
      console.info('API: starting mock feed fallback (after retries)')
      mockFeed.start()
      S.fallbackUnsub = mockFeed.subscribe((payload) => {
        // inform all subscribers
        S.subscribers.forEach(cb => {
          try { cb(payload) } catch(e) { console.error('subscriber cb error', e) }
        })
      })
    }

    const notifyAll = (payload) => {
      S.subscribers.forEach(cb => {
        try { cb(payload) } catch (e) { console.error('subscriber cb error', e) }
      })
    }

    const attempt = () => {
      if (S.closed) return
      attempts++
      const base = this.baseURL || 'http://localhost:8000'
      // make wsUrl robust: handle http/https variants
      let wsUrl
      try {
        const parsed = new URL(base)
        wsUrl = (parsed.protocol === 'https:' ? 'wss:' : 'ws:') + '//' + parsed.host + '/ws/boats'
      } catch (e) {
        wsUrl = base.replace(/^http/, 'ws') + '/ws/boats'
      }

      let ws
      try {
        ws = new WebSocket(wsUrl)
      } catch (e) {
        console.warn('API: WebSocket construct failed', e)
        scheduleRetry()
        return
      }

      S.ws = ws

      ws.onopen = () => {
        console.info('API: WebSocket connected', wsUrl)
        // if we had mock fallback running, stop it
        if (S.fallbackUnsub) {
          try { S.fallbackUnsub(); S.fallbackUnsub = null } catch(e) {}
        }
        attempts = 0
      }

      ws.onmessage = (ev) => {
        try {
          const data = typeof ev.data === 'string' ? JSON.parse(ev.data) : ev.data
          notifyAll(data)
        } catch (err) {
          console.error('API: failed to parse WS message', err)
        }
      }

      ws.onerror = (ev) => {
        console.warn('API: WebSocket error', ev)
        // don't immediately fallback; allow retries
      }

      ws.onclose = (ev) => {
        console.info('API: WebSocket closed', ev)
        S.ws = null
        if (S.subscribers.size === 0) {
          // nobody listening — stop trying
          S.trying = false
          return
        }
        if (attempts >= maxAttempts) {
          // Give a short grace for a late onopen, then start mock
          setTimeout(() => {
            if (!S.ws && !S.fallbackUnsub) startMockFallback()
          }, 250)
          S.trying = false
          return
        }
        // exponential backoff retry
        const delay = Math.min(5000, baseDelay * Math.pow(2, attempts))
        setTimeout(attempt, delay)
      }
    }

    const scheduleRetry = () => {
      if (S.closed) return
      if (attempts >= maxAttempts) {
        startMockFallback()
        S.trying = false
        return
      }
      const delay = Math.min(5000, baseDelay * Math.pow(2, attempts))
      setTimeout(attempt, delay)
    }

    // begin first attempt
    attempt()

    return localHandle
  }

  // helpers to control the mock from app/console in dev
  mock = {
    start: (ms) => mockFeed.start(ms),
    stop: () => mockFeed.stop(),
    setActive: (v) => mockFeed.setActive(v),
    getBoats: () => mockFeed.getBoats()
  }
}

const apiInstance = new ApiService()
export default apiInstance
