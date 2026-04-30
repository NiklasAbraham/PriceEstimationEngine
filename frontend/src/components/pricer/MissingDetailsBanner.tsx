import { usePricingStore } from '@/store/pricingStore'

export default function MissingDetailsBanner() {
  const { missingDetails } = usePricingStore()
  if (!missingDetails.length) return null

  return (
    <div className="rounded-lg border border-warning/30 bg-warning/10 px-4 py-3 text-sm">
      <span className="font-semibold text-warning uppercase tracking-wide text-xs">
        Missing details — pricing may be less accurate
      </span>
      <p className="mt-1 text-gray-400">{missingDetails.join(', ')}</p>
    </div>
  )
}
