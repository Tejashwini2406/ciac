import React from 'react';
import AlertsPanel from '../components/alerts/AlertsPanel';

const Alerts = () => {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Alerts</h1>
      <AlertsPanel />
    </div>
  );
};

export default Alerts;
