import React from 'react';
import BoatsTable from '../components/table/BoatsTable';

const Boats = () => {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Boats</h1>
      <BoatsTable />
    </div>
  );
};

export default Boats;
