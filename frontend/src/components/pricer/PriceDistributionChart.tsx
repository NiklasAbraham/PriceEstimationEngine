import { usePricingStore } from '@/store/pricingStore'
import { formatUSD } from '@/utils/formatters'
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ReferenceLine, ResponsiveContainer,
} from 'recharts'

export default function PriceDistributionChart() {
  const { priceResult } = usePricingStore()
  if (!priceResult) return null

  // Build approximate bell-curve data points from percentile anchors
  const { p10, p25, p50, p75, p90 } = priceResult
  const data = [
    { price: p10 * 0.8, density: 0 },
    { price: p10, density: 0.3 },
    { price: p25, density: 0.65 },
    { price: p50, density: 1 },
    { price: p75, density: 0.65 },
    { price: p90, density: 0.3 },
    { price: p90 * 1.2, density: 0 },
  ]

  return (
    <div className="h-40">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
          <defs>
            <linearGradient id="priceGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#6366f1" stopOpacity={0.4} />
              <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
            </linearGradient>
          </defs>
          <XAxis dataKey="price" tickFormatter={(v) => formatUSD(v)} tick={{ fill: '#6b7280', fontSize: 10 }} />
          <YAxis hide />
          <Tooltip formatter={(v: number) => formatUSD(v)} labelFormatter={(v) => formatUSD(Number(v))} />
          <ReferenceLine x={p10} stroke="#6b7280" strokeDasharray="3 3" label={{ value: 'P10', fill: '#6b7280', fontSize: 10 }} />
          <ReferenceLine x={p50} stroke="#6366f1" label={{ value: 'P50', fill: '#818cf8', fontSize: 10 }} />
          <ReferenceLine x={p90} stroke="#6b7280" strokeDasharray="3 3" label={{ value: 'P90', fill: '#6b7280', fontSize: 10 }} />
          <Area type="monotone" dataKey="density" stroke="#6366f1" fill="url(#priceGradient)" strokeWidth={2} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}
