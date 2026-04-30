import type { ProductProfile, AutoCorrection, PriceResult } from './api'

export interface SSEStageUpdate {
  type: 'stage_update'
  stage: 'analyzing' | 'price_lookup' | 'planning' | 'dispatching' | 'fusing'
  status: 'started' | 'completed' | 'error'
  duration_s?: number
  ts: number
}

export interface SSEProfileReady {
  type: 'profile_ready'
  profile: ProductProfile
  auto_corrections: AutoCorrection[]
  value_drivers: string[]
  missing_details: string[]
}

export interface SSEPriceReady {
  type: 'price_ready'
  result: PriceResult
}

export interface SSERunCompleted {
  type: 'run_completed'
  run_id: string
  total_duration_s: number | null
}

export interface SSERunError {
  type: 'run_error'
  run_id: string
  error: string
  stage: string
}

export type SSEEvent =
  | SSEStageUpdate
  | SSEProfileReady
  | SSEPriceReady
  | SSERunCompleted
  | SSERunError
