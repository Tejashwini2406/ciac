import React from 'react'
import { Sparklines, SparklinesLine } from 'react-sparklines'

export default function SparklineCard({ label, value, data }) {
  return (
    <div className="bg-white dark:bg-slate-800 rounded-lg p-4 shadow-sm border border-gray-100 dark:border-slate-700">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-500 dark:text-gray-400">{label}</p>
          <p className="text-xl font-semibold mt-1">{value}</p>
        </div>
        <div style={{ width: 120, height: 40 }}>
          <Sparklines data={data} limit={20} width={120} height={40}>
            <SparklinesLine color="#0ea5e9" />
          </Sparklines>
        </div>
      </div>
    </div>
  )
}
