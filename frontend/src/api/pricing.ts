import client from './client'
import type { AdminMetrics, PaginatedRuns } from '@/types/api'

export interface CreateRunResponse {
  run_id: string
  status: string
  created_at: string
}

export async function createRun(rawQuery: string, region = 'US'): Promise<CreateRunResponse> {
  const res = await client.post('/api/v1/runs', { raw_query: rawQuery, region })
  return res.data
}

export async function getRun(runId: string) {
  const res = await client.get(`/api/v1/runs/${runId}`)
  return res.data
}

export async function getAdminRuns(params: {
  page?: number
  limit?: number
  status?: string
  search?: string
}): Promise<PaginatedRuns> {
  const res = await client.get('/api/v1/admin/runs', {
    params,
    headers: { Authorization: `Bearer ${import.meta.env.VITE_ADMIN_API_KEY}` },
  })
  return res.data
}

export async function getAdminRunDetail(runId: string) {
  const res = await client.get(`/api/v1/admin/runs/${runId}`, {
    headers: { Authorization: `Bearer ${import.meta.env.VITE_ADMIN_API_KEY}` },
  })
  return res.data
}

export async function getAdminMetrics(): Promise<AdminMetrics> {
  const res = await client.get('/api/v1/admin/metrics', {
    headers: { Authorization: `Bearer ${import.meta.env.VITE_ADMIN_API_KEY}` },
  })
  return res.data
}

export interface LLMConfig {
  provider: 'anthropic' | 'ollama'
  model: string
  suggested_ollama_models: string[]
}

export async function getLLMConfig(): Promise<LLMConfig> {
  const res = await client.get('/api/v1/admin/config', {
    headers: { Authorization: `Bearer ${import.meta.env.VITE_ADMIN_API_KEY}` },
  })
  return res.data
}

export async function setLLMConfig(provider: 'anthropic' | 'ollama', model?: string): Promise<LLMConfig> {
  const res = await client.post(
    '/api/v1/admin/config',
    { provider, model },
    { headers: { Authorization: `Bearer ${import.meta.env.VITE_ADMIN_API_KEY}` } }
  )
  return res.data
}
