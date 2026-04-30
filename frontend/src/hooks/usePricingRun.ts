import { useCallback, useState } from 'react'
import { createRun } from '@/api/pricing'
import { createSSEConnection } from '@/api/sse'
import { usePricingStore } from '@/store/pricingStore'
import type { SSEEvent } from '@/types/sse'

export function usePricingRun() {
  const store = usePricingStore()
  const [error, setError] = useState<string | null>(null)

  const submit = useCallback(async (rawQuery: string, region = 'US') => {
    store.reset()
    setError(null)

    let run_id: string
    let created_at: string

    try {
      const res = await createRun(rawQuery, region)
      run_id = res.run_id
      created_at = res.created_at
    } catch (err: any) {
      const msg = err?.response?.data?.detail ?? err?.message ?? 'Could not reach backend'
      setError(`Failed to start run: ${msg}`)
      return
    }

    store.setRunId(run_id)
    store.setStatus('analyzing')
    store.addToHistory({ run_id, query: rawQuery, status: 'analyzing', created_at })

    const close = createSSEConnection(
      run_id,
      (event: SSEEvent) => {
        switch (event.type) {
          case 'stage_update':
            store.setStageUpdate(event.stage, event.status)
            store.setStatus(event.stage)
            break
          case 'profile_ready':
            store.setProfile(
              event.profile,
              event.auto_corrections,
              event.value_drivers,
              event.missing_details
            )
            break
          case 'price_ready':
            store.setPriceResult(event.result)
            break
          case 'run_completed':
            store.setStatus('completed')
            store.updateHistoryStatus(run_id, 'completed')
            close()
            break
          case 'run_error':
            store.setStatus('error')
            store.updateHistoryStatus(run_id, 'error')
            setError(`Pipeline error: ${event.error}`)
            close()
            break
        }
      },
      () => {
        setTimeout(() => {
          if (store.currentStatus !== 'completed') {
            store.setStatus('error')
            setError('Lost connection to backend. Is the server running?')
          }
        }, 3000)
      }
    )
  }, [store])

  const isRunning = store.currentStatus !== null &&
    store.currentStatus !== 'completed' &&
    store.currentStatus !== 'error'

  return { submit, isRunning, error }
}
