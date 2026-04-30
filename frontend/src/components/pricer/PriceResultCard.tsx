import Card from '@/components/ui/Card'
import { usePricingStore } from '@/store/pricingStore'
import { formatUSD } from '@/utils/formatters'

export default function PriceResultCard() {
  const { priceResult } = usePricingStore()
  if (!priceResult) return null

  const grades = [
    { label: 'Grade A', value: priceResult.grade_a_fmv, color: 'text-status-completed' },
    { label: 'Grade B', value: priceResult.grade_b_fmv, color: 'text-accent' },
    { label: 'Grade C', value: priceResult.grade_c_fmv, color: 'text-status-error' },
  ]

  const confidenceColor = {
    high: 'text-status-completed',
    medium: 'text-correction',
    low: 'text-status-error',
  }[priceResult.confidence]

  return (
    <Card className="p-5 space-y-5">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-300">Price Estimate</h2>
        <span className={`text-xs font-medium ${confidenceColor}`}>
          {priceResult.confidence} confidence · {priceResult.sample_count} samples
        </span>
      </div>

      {/* Median FMV hero */}
      <div className="text-center">
        <p className="text-4xl font-bold text-white">{formatUSD(priceResult.p50)}</p>
        <p className="mt-1 text-sm text-gray-500">Median market value</p>
      </div>

      {/* Distribution range */}
      <div className="grid grid-cols-3 gap-3 text-center">
        <div>
          <p className="text-xs text-gray-500">P10</p>
          <p className="text-sm font-medium text-gray-300">{formatUSD(priceResult.p10)}</p>
        </div>
        <div>
          <p className="text-xs text-gray-500">P50</p>
          <p className="text-sm font-semibold text-white">{formatUSD(priceResult.p50)}</p>
        </div>
        <div>
          <p className="text-xs text-gray-500">P90</p>
          <p className="text-sm font-medium text-gray-300">{formatUSD(priceResult.p90)}</p>
        </div>
      </div>

      {/* Grade FMVs */}
      <div className="grid grid-cols-3 gap-3">
        {grades.map((g) =>
          g.value ? (
            <div key={g.label} className="rounded-lg bg-bg-elevated px-3 py-2 text-center">
              <p className="text-xs text-gray-500">{g.label}</p>
              <p className={`text-sm font-semibold ${g.color}`}>{formatUSD(g.value)}</p>
            </div>
          ) : null
        )}
      </div>
    </Card>
  )
}
