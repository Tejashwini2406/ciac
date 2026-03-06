const listeners = {}

export function subscribe(event, cb) {
  if (!listeners[event]) listeners[event] = []
  listeners[event].push(cb)
  return () => {
    listeners[event] = listeners[event].filter((f) => f !== cb)
  }
}

export function publish(event, payload) {
  if (!listeners[event]) return
  listeners[event].forEach((cb) => cb(payload))
}

export default { subscribe, publish }
