import Badge from '@/components/ui/Badge'
import { useAdminRuns } from '@/hooks/useAdminRuns'
import { useAdminStore } from '@/store/adminStore'
import { formatDate, formatDuration, formatTimestamp } from '@/utils/formatters'

export default function RunsTable() {
  const { data, isLoading } = useAdminRuns()
  const { selectRun, setPage, page } = useAdminStore()

  if (isLoading) return <p className="text-sm text-gray-500">Loading…</p>
  if (!data) return null

  return (
    <div>
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-bg-border text-xs uppercase tracking-wide text-gray-500">
            <th className="py-3 pr-4">Query</th>
            <th className="py-3 pr-4">Status</th>
            <th className="py-3 pr-4">Region</th>
            <th className="py-3 pr-4">Created</th>
            <th className="py-3">Duration</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-bg-border">
          {data.items.map((run) => (
            <tr
              key={run.id}
              className="cursor-pointer hover:bg-bg-elevated"
              onClick={() => selectRun(run.id)}
            >
              <td className="max-w-xs truncate py-3 pr-4 font-mono text-xs text-gray-300">{run.raw_query}</td>
              <td className="py-3 pr-4"><Badge status={run.status} /></td>
              <td className="py-3 pr-4 text-gray-400">{run.region}</td>
              <td className="py-3 pr-4 text-gray-400">{formatTimestamp(run.created_at)}</td>
              <td className="py-3 text-gray-400">{formatDuration(run.total_duration_s)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="mt-4 flex items-center justify-between text-xs text-gray-500">
        <span>{data.total} total runs</span>
        <div className="flex gap-2">
          <button disabled={page <= 1} onClick={() => setPage(page - 1)} className="disabled:opacity-40">← Prev</button>
          <span>Page {page}</span>
          <button disabled={page * data.limit >= data.total} onClick={() => setPage(page + 1)} className="disabled:opacity-40">Next →</button>
        </div>
      </div>
    </div>
  )
}
