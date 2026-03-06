# Maritime Monitoring Dashboard (Desktop demo)

This is a desktop-first demo React dashboard for maritime/device monitoring.

Features
- Tailwind CSS for styling, light/dark themes
- React + Vite scaffold
- Map (Leaflet + OpenStreetMap) with boat markers
- Alerts panel with filtering and map centering
- KPIs, charts (Recharts), sparklines
- Boats table with search, sorting, pagination
- Mock realtime feed (mockFeed) simulates boat updates and alerts
- i18n with English, Hindi, Kannada (react-i18next)
- Export CSV helper

Run locally

```bash
cd dashboard
npm install
npm run dev
```

Open http://localhost:3000 in your browser. The app is desktop-optimized (≥1024px).

Demo Mode
- Use the topbar Demo Mode toggle to start/stop the mock realtime feed.
- To integrate a real backend, replace `src/services/mockFeed.js` with a WebSocket or REST service and publish updates through the same subscribe() API.

Swap to real backend example (quick):
- Replace `mockFeed.subscribe` with a WebSocket client (`new WebSocket(url)`) and call the existing callback on message.
- Use `publish('alert:clicked', alert)` events to drive map centering from external sources.

Project structure (important files)
- `src/`: React code
  - `components/`: modular components
  - `pages/Dashboard.jsx`: main page assembling components
  - `services/mockFeed.js`: mock real-time feed
  - `services/eventBus.js`: simple pub/sub for inter-component events
  - `i18n/`: translations and setup
  - `data/boats.json`, `data/alerts.json`: demo data

Notes
- The map uses Leaflet + OpenStreetMap tiles (no API key required).
- Clustering is provided via `leaflet.markercluster` CSS included; for production you can add a React wrapper if needed.

Customization
- Change demo boats in `src/data/boats.json`.
- Translation files: `src/i18n/locales/*.json`.
- Theme saved to `localStorage['theme']`.

