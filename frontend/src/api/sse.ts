import type { SSEEvent } from '@/types/sse'

export function createSSEConnection(
  runId: string,
  onEvent: (event: SSEEvent) => void,
  onError?: (err: Event) => void
): () => void {
  const es = new EventSource(`/api/v1/runs/${runId}/stream`)

  const eventTypes: SSEEvent['type'][] = [
    'stage_update',
    'profile_ready',
    'price_ready',
    'run_completed',
    'run_error',
  ]

  eventTypes.forEach((type) => {
    es.addEventListener(type, (e: MessageEvent) => {
      try {
        onEvent(JSON.parse(e.data) as SSEEvent)
      } catch {
        // malformed event — ignore
      }
    })
  })

  if (onError) es.onerror = onError

  return () => es.close()
}
