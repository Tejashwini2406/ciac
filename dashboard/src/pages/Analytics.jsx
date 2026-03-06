import React, { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import DonutChart from '../components/charts/DonutChart';
import api from '../services/api';

const Analytics = () => {
  const { t } = useTranslation();
  const [alerts, setAlerts] = useState([]);
  const [ws, setWs] = useState(null);

  useEffect(() => {
    // Fetch initial data
    const fetchData = async () => {
      try {
        const alertsData = await api.getAlerts();
        setAlerts(alertsData);
      } catch (error) {
        console.error('Failed to fetch alerts:', error);
      }
    };

    fetchData();

    // Connect to WebSocket for real-time updates
    const websocket = api.connectWebSocket((data) => {
      if (data.alerts) setAlerts(data.alerts);
    });
    setWs(websocket);

    return () => {
      if (websocket) websocket.close();
    };
  }, []);

  const alertsBySeverity = {
    critical: alerts.filter(a => a.severity === 'critical').length,
    high: alerts.filter(a => a.severity === 'high').length,
    medium: alerts.filter(a => a.severity === 'medium').length,
    low: alerts.filter(a => a.severity === 'low').length,
  };

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">{t('analytics')}</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <DonutChart title={t('alertsBySeverity')} data={alertsBySeverity} />
      </div>
    </div>
  );
};

export default Analytics;
