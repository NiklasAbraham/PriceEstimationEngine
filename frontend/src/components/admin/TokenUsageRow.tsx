import type { PipelineStage } from '@/types/api'
import { STAGE_LABELS } from '@/utils/constants'

interface Props {
  stages: PipelineStage[]
}

export default function TokenUsageRow({ stages }: Props) {
  const aiStages = stages.filter((s) => s.token_usage_json)
  if (!aiStages.length) return null

  return (
    <div className="space-y-1">
      <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">Token usage</p>
      <div className="space-y-1">
        {aiStages.map((s) => (
          <div key={s.stage_name} className="flex items-center justify-between text-xs">
            <span className="text-gray-400">{STAGE_LABELS[s.stage_name] ?? s.stage_name}</span>
            <span className="text-gray-500 font-mono">
              {s.token_usage_json!.input_tokens.toLocaleString()} in ·{' '}
              {s.token_usage_json!.output_tokens.toLocaleString()} out
              {s.token_usage_json!.cache_read_tokens > 0 && (
                <span className="ml-1 text-accent/70">· {s.token_usage_json!.cache_read_tokens.toLocaleString()} cached</span>
              )}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
