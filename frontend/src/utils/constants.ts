export const PIPELINE_STAGES = [
  'analyzing',
  'price_lookup',
  'planning',
  'dispatching',
  'fusing',
] as const

export const STAGE_LABELS: Record<string, string> = {
  analyzing: 'Analyzing',
  price_lookup: 'Price Lookup',
  planning: 'Planning',
  dispatching: 'Dispatching',
  fusing: 'Fusing',
}

export const STATUS_COLORS: Record<string, string> = {
  pending: 'text-status-pending',
  analyzing: 'text-status-analyzing',
  price_lookup: 'text-status-analyzing',
  planning: 'text-status-analyzing',
  dispatching: 'text-status-analyzing',
  fusing: 'text-status-analyzing',
  completed: 'text-status-completed',
  error: 'text-status-error',
}

export const STATUS_BG: Record<string, string> = {
  pending: 'bg-status-pending/20 text-status-pending',
  analyzing: 'bg-status-analyzing/20 text-status-analyzing',
  completed: 'bg-status-completed/20 text-status-completed',
  error: 'bg-status-error/20 text-status-error',
}
