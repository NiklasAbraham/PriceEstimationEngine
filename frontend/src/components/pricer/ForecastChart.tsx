import { usePricingStore } from '@/store/pricingStore'
import { formatUSD } from '@/utils/formatters'
import {
  LineChart, Line, XAxis, YAxis, Tooltip, Area, AreaChart,
  CartesianGrid, ReferenceLine, ResponsiveContainer,
} from 'recharts'

export default function ForecastChart() {
  const { priceResult } = usePricingStore()
  if (!priceResult?.forecast_json?.length) return null

  const data = priceResult.forecast_json.slice(0, 90)

  return (
    <div>
      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-gray-500">90-Day Forecast</p>
      <div className="h-40">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
            <defs>
              <linearGradient id="ciGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#6366f1" stopOpacity={0.2} />
                <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" />
            <XAxis
              dataKey="date"
              tick={{ fill: '#6b7280', fontSize: 10 }}
              tickFormatter={(v) => v.slice(5)}
              interval={29}
            />
            <YAxis tickFormatter={(v) => formatUSD(v)} tick={{ fill: '#6b7280', fontSize: 10 }} width={60} />
            <Tooltip formatter={(v: number) => formatUSD(v)} />
            <Area type="monotone" dataKey="upper" stroke="none" fill="url(#ciGradient)" />
            <Area type="monotone" dataKey="lower" stroke="none" fill="#0f0f11" />
            <Line type="monotone" dataKey="price" stroke="#6366f1" strokeWidth={2} dot={false} strokeDasharray="5 3" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
