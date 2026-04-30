import Card from '@/components/ui/Card'
import AutoCorrectionBanner from './AutoCorrectionBanner'
import MissingDetailsBanner from './MissingDetailsBanner'
import ValueDriversGrid from './ValueDriversGrid'
import { usePricingStore } from '@/store/pricingStore'

const PROFILE_FIELDS: { key: string; label: string }[] = [
  { key: 'category', label: 'Category' },
  { key: 'product', label: 'Product' },
  { key: 'color', label: 'Color' },
  { key: 'storage_gb', label: 'Storage' },
  { key: 'condition', label: 'Condition' },
  { key: 'battery_health_pct', label: 'Battery Health' },
  { key: 'cycle_count', label: 'Cycle Count' },
  { key: 'carrier', label: 'Carrier' },
  { key: 'carrier_lock', label: 'Carrier Lock' },
  { key: 'repair_history', label: 'Repair History' },
]

export default function ProductProfileCard() {
  const { profile } = usePricingStore()
  if (!profile) return null

  const getValue = (key: string) => {
    const v = (profile as any)[key]
    if (v === null || v === undefined) return null
    if (key === 'battery_health_pct') return `${v}%`
    if (key === 'storage_gb') return `${v} GB`
    return String(v)
  }

  return (
    <Card className="divide-y divide-bg-border">
      <div className="px-5 py-4">
        <h2 className="text-sm font-semibold text-gray-300">Product Profile</h2>
      </div>

      <div className="divide-y divide-bg-border">
        {PROFILE_FIELDS.map(({ key, label }) => {
          const value = getValue(key)
          if (!value) return null
          return (
            <div key={key} className="flex items-center justify-between px-5 py-3">
              <span className="text-sm text-gray-400">{label}</span>
              <span className="text-sm font-medium text-white">{value}</span>
            </div>
          )
        })}
      </div>

      <div className="space-y-3 px-5 py-4">
        <AutoCorrectionBanner />
        <div>
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-gray-500">Value Drivers</p>
          <ValueDriversGrid />
        </div>
        <MissingDetailsBanner />
      </div>
    </Card>
  )
}
