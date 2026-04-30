export type RunStatus =
  | 'pending'
  | 'analyzing'
  | 'price_lookup'
  | 'planning'
  | 'dispatching'
  | 'fusing'
  | 'completed'
  | 'error'

export interface AutoCorrection {
  field: string
  original: string
  corrected: string
  reason: string
}

export interface ProductProfile {
  category: string
  product: string
  color: string | null
  storage_gb: number | null
  condition: 'Poor' | 'Fair' | 'Good' | 'Excellent' | 'Like New' | null
  battery_health_pct: number | null
  cycle_count: number | null
  carrier: string | null
  carrier_lock: 'Locked' | 'Unlocked' | null
  repair_history: string | null
}

export interface ForecastPoint {
  date: string
  price: number
  lower: number
  upper: number
}

export interface PriceResult {
  p10: number
  p25: number
  p50: number
  p75: number
  p90: number
  grade_a_fmv: number | null
  grade_b_fmv: number | null
  grade_c_fmv: number | null
  bulk_weighted_fmv: number | null
  sample_count: number
  confidence: 'low' | 'medium' | 'high'
  forecast_json: ForecastPoint[] | null
}

export interface PipelineStage {
  stage_name: string
  status: 'started' | 'completed' | 'error'
  started_at: string
  completed_at: string | null
  duration_s: number | null
  token_usage_json: {
    input_tokens: number
    output_tokens: number
    cache_read_tokens: number
  } | null
}

export interface PricingRunListItem {
  id: string
  raw_query: string
  status: RunStatus
  region: string
  created_at: string
  total_duration_s: number | null
}

export interface AdminMetrics {
  total_runs: number
  success_rate: number
  avg_duration_s: number | null
  runs_last_24h: number
}

export interface PaginatedRuns {
  items: PricingRunListItem[]
  total: number
  page: number
  limit: number
}
