import { usePricingStore } from '@/store/pricingStore'

export default function AutoCorrectionBanner() {
  const { autoCorrections } = usePricingStore()
  if (!autoCorrections.length) return null

  return (
    <div className="space-y-2">
      {autoCorrections.map((c, i) => (
        <div key={i} className="rounded-lg border border-correction/30 bg-correction/10 px-4 py-3 text-sm">
          <span className="font-semibold text-correction uppercase tracking-wide text-xs">Auto-corrected</span>
          <p className="mt-1 text-gray-300">
            {c.field}:{' '}
            <span className="line-through text-gray-500">{c.original}</span>
            {' → '}
            <span className="font-medium text-white">{c.corrected}</span>
            {c.reason && <span className="ml-2 text-gray-400">— {c.reason}</span>}
          </p>
        </div>
      ))}
    </div>
  )
}
