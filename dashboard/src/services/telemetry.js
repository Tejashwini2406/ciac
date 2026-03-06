// src/services/telemetry.js

// Determine WS URL safely (no process, no import.meta errors)
let WS_URL = "ws://localhost:5001";

// Allow override via window (optional debugging)
if (typeof window !== "undefined") {
  if (window.REACT_APP_WS_URL) WS_URL = window.REACT_APP_WS_URL;
  if (window.VITE_WS_URL) WS_URL = window.VITE_WS_URL;
}

let socket = null;
let listeners = new Set();
let reconnectTimer = null;
let closing = false;

function connect() {
  if (socket || closing) return;

  try {
    socket = new WebSocket(WS_URL);
  } catch (e) {
    console.warn("WS construct error:", e);
    scheduleReconnect();
    return;
  }

  socket.onopen = () => {
    console.log("[telemetry] connected to", WS_URL);
    if (reconnectTimer) clearTimeout(reconnectTimer);
  };

  socket.onmessage = (event) => {
    let data = event.data;
    try {
      data = JSON.parse(event.data);
    } catch (_) { /* keep raw */ }

    listeners.forEach(cb => {
      try { cb(data); } catch (e) { console.warn("listener error:", e); }
    });
  };

  socket.onerror = (e) => {
    console.warn("WS error:", e);
  };

  socket.onclose = () => {
    console.warn("[telemetry] disconnected");
    socket = null;
    if (!closing) scheduleReconnect();
  };
}

function scheduleReconnect() {
  if (reconnectTimer) return;
  reconnectTimer = setTimeout(() => {
    reconnectTimer = null;
    connect();
  }, 2000);
}

export function subscribeTelemetry(cb) {
  listeners.add(cb);
  connect();

  return () => {
    listeners.delete(cb);

    if (listeners.size === 0) {
      closing = true;
      try { if (socket) socket.close(); } catch (_) {}
      socket = null;
      setTimeout(() => { closing = false; }, 200);
    }
  };
}

export default { subscribeTelemetry };
