import { usePricingStore } from '@/store/pricingStore'

export default function ValueDriversGrid() {
  const { profile, valueDrivers } = usePricingStore()
  if (!profile || !valueDrivers.length) return null

  const driverValues: Record<string, string | number | null> = {
    battery_health_pct: profile.battery_health_pct ? `${profile.battery_health_pct}%` : null,
    cycle_count: profile.cycle_count,
    color: profile.color,
    condition: profile.condition,
    storage_gb: profile.storage_gb ? `${profile.storage_gb} GB` : null,
    carrier_lock: profile.carrier_lock,
  }

  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      {valueDrivers.map((driver) => {
        const val = driverValues[driver]
        if (val === null || val === undefined) return null
        return (
          <div key={driver} className="rounded-lg border border-bg-border bg-bg-elevated px-3 py-2">
            <p className="text-xs text-gray-500 capitalize">{driver.replace(/_/g, ' ')}</p>
            <p className="mt-0.5 text-sm font-medium text-white">{String(val)}</p>
          </div>
        )
      })}
    </div>
  )
}
