import { useQuery } from '@tanstack/react-query'
import { getAdminRunDetail } from '@/api/pricing'
import { useAdminStore } from '@/store/adminStore'
import Badge from '@/components/ui/Badge'
import StageDurationBar from './StageDurationBar'
import TokenUsageRow from './TokenUsageRow'
import { formatDate, formatDuration } from '@/utils/formatters'

export default function RunDetailDrawer() {
  const { selectedRunId, drawerOpen, closeDrawer } = useAdminStore()

  const { data } = useQuery({
    queryKey: ['admin-run-detail', selectedRunId],
    queryFn: () => getAdminRunDetail(selectedRunId!),
    enabled: !!selectedRunId && drawerOpen,
  })

  if (!drawerOpen) return null

  return (
    <div className="fixed inset-y-0 right-0 z-50 flex w-full max-w-lg flex-col border-l border-bg-border bg-bg-card shadow-2xl">
      <div className="flex items-center justify-between border-b border-bg-border px-5 py-4">
        <h2 className="text-sm font-semibold text-white">Run Detail</h2>
        <button onClick={closeDrawer} className="text-gray-500 hover:text-white">✕</button>
      </div>

      {data ? (
        <div className="flex-1 overflow-y-auto space-y-6 p-5">
          <div className="space-y-1">
            <p className="text-xs text-gray-500 font-mono">{data.run.id}</p>
            <p className="text-sm text-gray-300">{data.run.raw_query}</p>
            <div className="flex items-center gap-3">
              <Badge status={data.run.status} />
              <span className="text-xs text-gray-500">{data.run.region}</span>
              <span className="text-xs text-gray-500">{formatDate(data.run.created_at)}</span>
              <span className="text-xs text-gray-500">{formatDuration(data.run.total_duration_s)}</span>
            </div>
          </div>

          {data.stages?.length > 0 && (
            <StageDurationBar stages={data.stages} totalDuration={data.run.total_duration_s} />
          )}
          {data.stages?.length > 0 && (
            <TokenUsageRow stages={data.stages} />
          )}

          {data.product_profile && (
            <div className="space-y-2">
              <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">Product Profile</p>
              <div className="rounded-lg bg-bg-elevated divide-y divide-bg-border">
                {Object.entries(data.product_profile).filter(([k, v]) => v !== null && !k.endsWith('_json') && k !== 'id' && k !== 'run_id' && k !== 'created_at').map(([k, v]) => (
                  <div key={k} className="flex justify-between px-3 py-2 text-xs">
                    <span className="text-gray-500 capitalize">{k.replace(/_/g, ' ')}</span>
                    <span className="text-white">{String(v)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {data.price_result && (
            <div className="space-y-2">
              <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">Price Result</p>
              <div className="grid grid-cols-5 gap-2 text-center">
                {(['p10', 'p25', 'p50', 'p75', 'p90'] as const).map((p) => (
                  <div key={p} className="rounded bg-bg-elevated py-2">
                    <p className="text-xs text-gray-500">{p.toUpperCase()}</p>
                    <p className="text-sm font-medium text-white">${data.price_result[p]}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="flex flex-1 items-center justify-center text-sm text-gray-500">Loading…</div>
      )}
    </div>
  )
}
