import { PIPELINE_STAGES, STAGE_LABELS } from '@/utils/constants'
import type { PipelineStage } from '@/types/api'
import { clsx } from 'clsx'

const STAGE_COLORS: Record<string, string> = {
  analyzing: 'bg-accent/70',
  price_lookup: 'bg-blue-500/70',
  planning: 'bg-purple-500/70',
  dispatching: 'bg-yellow-500/70',
  fusing: 'bg-status-completed/70',
}

interface Props {
  stages: PipelineStage[]
  totalDuration: number | null
}

export default function StageDurationBar({ stages, totalDuration }: Props) {
  if (!totalDuration || !stages.length) return null

  return (
    <div className="space-y-1">
      <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">Pipeline stages</p>
      <div className="flex h-4 w-full overflow-hidden rounded-full bg-bg-elevated">
        {stages.map((s) => {
          const pct = ((s.duration_s ?? 0) / totalDuration) * 100
          return (
            <div
              key={s.stage_name}
              title={`${STAGE_LABELS[s.stage_name] ?? s.stage_name}: ${s.duration_s?.toFixed(1)}s`}
              className={clsx('h-full', STAGE_COLORS[s.stage_name] ?? 'bg-gray-500/70')}
              style={{ width: `${pct}%` }}
            />
          )
        })}
      </div>
      <div className="flex gap-4 flex-wrap">
        {stages.map((s) => (
          <div key={s.stage_name} className="flex items-center gap-1 text-xs text-gray-400">
            <span className={clsx('h-2 w-2 rounded-full', STAGE_COLORS[s.stage_name] ?? 'bg-gray-500')} />
            {STAGE_LABELS[s.stage_name] ?? s.stage_name}
            <span className="text-gray-600">{s.duration_s?.toFixed(1)}s</span>
          </div>
        ))}
      </div>
    </div>
  )
}
