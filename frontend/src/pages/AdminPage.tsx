import MetricsBar from '@/components/admin/MetricsBar'
import LLMToggle from '@/components/admin/LLMToggle'
import RunsTable from '@/components/admin/RunsTable'
import RunDetailDrawer from '@/components/admin/RunDetailDrawer'
import { useAdminStore } from '@/store/adminStore'

export default function AdminPage() {
  const { setSearch, setStatusFilter, search, statusFilter } = useAdminStore()

  return (
    <div className="min-h-screen bg-bg-base">
      <div className="mx-auto max-w-6xl px-4 py-10">
        <div className="mb-4 flex items-center justify-between">
          <h1 className="text-xl font-bold text-white">Pricing Intelligence</h1>
          <MetricsBar />
        </div>

        {/* LLM provider toggle */}
        <div className="mb-6 flex items-center gap-2 rounded-xl border border-bg-border bg-bg-card px-4 py-3">
          <span className="text-xs font-semibold uppercase tracking-wide text-gray-500 mr-2">LLM</span>
          <LLMToggle />
        </div>

        {/* Filters */}
        <div className="mb-4 flex gap-3">
          <input
            type="text"
            placeholder="Search queries…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="rounded-lg border border-bg-border bg-bg-card px-3 py-2 text-sm text-white placeholder-gray-500 focus:border-accent focus:outline-none"
          />
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-lg border border-bg-border bg-bg-card px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
          >
            <option value="">All statuses</option>
            <option value="completed">Completed</option>
            <option value="error">Error</option>
            <option value="analyzing">In progress</option>
          </select>
        </div>

        <RunsTable />
      </div>

      <RunDetailDrawer />
    </div>
  )
}
