import Badge from '@/components/ui/Badge'
import { usePricingStore } from '@/store/pricingStore'
import { formatTimestamp } from '@/utils/formatters'

export default function SessionHistory() {
  const { sessionHistory } = usePricingStore()

  return (
    <div className="rounded-xl border border-bg-border bg-bg-card p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-gray-300">Session history</h3>
        <button className="text-xs text-gray-500 hover:text-gray-300">Clear</button>
      </div>
      {sessionHistory.length === 0 ? (
        <p className="text-xs text-gray-500">No queries yet.</p>
      ) : (
        <ul className="space-y-2">
          {sessionHistory.map((item) => (
            <li key={item.run_id} className="flex items-start justify-between gap-2">
              <div className="min-w-0">
                <p className="truncate text-xs text-gray-300">{item.query}</p>
                <p className="text-xs text-gray-600">{formatTimestamp(item.created_at)}</p>
              </div>
              <Badge status={item.status} />
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
