import { useQuery } from '@tanstack/react-query'
import { getAdminRuns } from '@/api/pricing'
import { useAdminStore } from '@/store/adminStore'

export function useAdminRuns() {
  const { page, search, statusFilter } = useAdminStore()

  return useQuery({
    queryKey: ['admin-runs', page, search, statusFilter],
    queryFn: () =>
      getAdminRuns({ page, limit: 20, search: search || undefined, status: statusFilter || undefined }),
    refetchInterval: 10_000,
  })
}
