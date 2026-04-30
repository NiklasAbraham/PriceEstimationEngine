import { useAdminMetrics } from '@/hooks/useAdminMetrics'
import { formatDuration } from '@/utils/formatters'

export default function MetricsBar() {
  const { data } = useAdminMetrics()
  if (!data) return null

  return (
    <div className="flex gap-6 text-sm">
      <div>
        <span className="text-gray-500">Total runs </span>
        <span className="font-semibold text-white">{data.total_runs.toLocaleString()}</span>
      </div>
      <div>
        <span className="text-gray-500">Success rate </span>
        <span className="font-semibold text-status-completed">{(data.success_rate * 100).toFixed(1)}%</span>
      </div>
      <div>
        <span className="text-gray-500">Avg duration </span>
        <span className="font-semibold text-white">{formatDuration(data.avg_duration_s)}</span>
      </div>
      <div>
        <span className="text-gray-500">Last 24h </span>
        <span className="font-semibold text-white">{data.runs_last_24h}</span>
      </div>
    </div>
  )
}
