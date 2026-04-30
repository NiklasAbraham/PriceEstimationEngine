import { useQuery } from '@tanstack/react-query'
import { getAdminMetrics } from '@/api/pricing'

export function useAdminMetrics() {
  return useQuery({
    queryKey: ['admin-metrics'],
    queryFn: getAdminMetrics,
    refetchInterval: 30_000,
  })
}
