import Spinner from '@/components/ui/Spinner'
import { usePricingStore } from '@/store/pricingStore'
import { STAGE_LABELS } from '@/utils/constants'

export default function PipelineStatus() {
  const { currentStatus, currentStage } = usePricingStore()

  if (!currentStatus || currentStatus === 'completed' || currentStatus === 'error') return null

  const label = currentStage ? STAGE_LABELS[currentStage] : 'Starting'

  return (
    <div className="flex items-center gap-3 rounded-lg border border-bg-border bg-bg-card px-4 py-3">
      <Spinner size="sm" />
      <span className="text-sm text-gray-300">
        {label === 'Dispatching' ? 'Selecting evidence channels' : label}…
      </span>
    </div>
  )
}
