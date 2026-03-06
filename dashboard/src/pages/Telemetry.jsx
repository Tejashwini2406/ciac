// TelemetrySSE.jsx
import React, { useEffect, useRef, useState } from "react";
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend
} from "recharts";

export default function TelemetrySSE({ streamUrl = "http://127.0.0.1:5001/stream", maxRows = 300 }) {
  const [rows, setRows] = useState([]); // newest first
  const [connected, setConnected] = useState(false);
  const [paused, setPaused] = useState(false);
  const bufferRef = useRef([]);

  useEffect(() => {
    const es = new EventSource(streamUrl);

    es.onopen = () => {
      console.log("SSE connected");
      setConnected(true);
    };
    es.onerror = (err) => {
      console.error("SSE error", err);
      setConnected(false);
      // EventSource will auto-reconnect
    };
    es.onmessage = (ev) => {
      try {
        const payload = JSON.parse(ev.data);
        const tsRaw = payload.ts ?? payload._recv_ts ?? Date.now() / 1000;
        const ts = typeof tsRaw === "number" ? tsRaw : (Date.parse(tsRaw) / 1000);
        const row = {
          ts,
          time: new Date(ts * 1000).toLocaleTimeString(),
          dht_temp_c: payload.dht_temp_c ?? null,
          dht_hum_pct: payload.dht_hum_pct ?? null,
          bmp_temp_c: payload.bmp_temp_c ?? null,
          bmp_pressure_hpa: payload.bmp_pressure_hpa ?? null,
          bmp_alt_m: payload.bmp_alt_m ?? null,
          raw: payload
        };

        if (paused) {
          bufferRef.current.unshift(row);
          if (bufferRef.current.length > 5000) bufferRef.current.length = 5000;
          return;
        }

        setRows(prev => {
          const next = [row, ...prev];
          if (next.length > maxRows) next.length = maxRows;
          return next;
        });
      } catch (e) {
        console.error("failed to parse SSE data", e, ev.data);
      }
    };

    return () => {
      es.close();
    };
  }, [streamUrl, paused, maxRows]);

  const flushBuffer = () => {
    const flush = bufferRef.current.splice(0).reverse();
    setRows(prev => {
      const next = [...flush, ...prev];
      if (next.length > maxRows) next.length = maxRows;
      return next;
    });
  };

  const chartData = [...rows].reverse().map(r => ({
    time: r.time,
    bmp_temp_c: r.bmp_temp_c,
    dht_temp_c: r.dht_temp_c,
    bmp_alt_m: r.bmp_alt_m
  }));

  return (
    <div className="p-3 space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">Live Telemetry (SSE)</h2>
        <div className="flex items-center gap-2">
          <div className="text-sm">{connected ? "connected" : "disconnected"}</div>
          <button onClick={() => setPaused(p => !p)} className="px-2 py-1 border rounded">
            {paused ? "Resume" : "Pause"}
          </button>
          {paused && <button onClick={flushBuffer} className="px-2 py-1 border rounded">Flush</button>}
          <div className="text-sm text-gray-600 ml-2">Rows: {rows.length}</div>
        </div>
      </div>

      <div style={{ height: 260 }}>
        <ResponsiveContainer>
          <LineChart data={chartData}>
            <XAxis dataKey="time" minTickGap={20} />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="bmp_temp_c" name="BMP temp" dot={false} />
            <Line type="monotone" dataKey="dht_temp_c" name="DHT temp" dot={false} />
            <Line type="monotone" dataKey="bmp_alt_m" name="Altitude" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="overflow-auto max-h-64 border rounded p-2">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left">
              <th>time</th><th>bmp_temp</th><th>dht_temp</th><th>hum%</th><th>pressure</th><th>alt m</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i} className="odd:bg-gray-50">
                <td>{r.time}</td>
                <td>{r.bmp_temp_c ?? "-"}</td>
                <td>{r.dht_temp_c ?? "-"}</td>
                <td>{r.dht_hum_pct ?? "-"}</td>
                <td>{r.bmp_pressure_hpa ?? "-"}</td>
                <td>{r.bmp_alt_m ?? "-"}</td>
              </tr>
            ))}
            {rows.length===0 && <tr><td colSpan={6} className="py-4 text-center">No data</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  );
}
