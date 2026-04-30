import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getLLMConfig, setLLMConfig } from '@/api/pricing'
import type { LLMConfig } from '@/api/pricing'
import { clsx } from 'clsx'

export default function LLMToggle() {
  const qc = useQueryClient()
  const [ollamaModel, setOllamaModel] = useState('')

  const { data, isLoading } = useQuery({
    queryKey: ['llm-config'],
    queryFn: getLLMConfig,
  })

  const mutation = useMutation({
    mutationFn: ({ provider, model }: { provider: 'anthropic' | 'ollama'; model?: string }) =>
      setLLMConfig(provider, model),
    onSuccess: (updated) => {
      qc.setQueryData<LLMConfig>(['llm-config'], (prev) =>
        prev ? { ...prev, ...updated } : updated
      )
    },
  })

  if (isLoading || !data) return null

  const isAnthropic = data.provider === 'anthropic'

  const switchTo = (provider: 'anthropic' | 'ollama') => {
    const model = provider === 'ollama' ? (ollamaModel || data.suggested_ollama_models[0]) : undefined
    mutation.mutate({ provider, model })
  }

  return (
    <div className="flex items-center gap-3">
      {/* Provider toggle pill */}
      <div className="flex rounded-lg border border-bg-border bg-bg-elevated p-0.5">
        <button
          onClick={() => switchTo('anthropic')}
          disabled={mutation.isPending}
          className={clsx(
            'flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition-colors',
            isAnthropic
              ? 'bg-accent text-white shadow'
              : 'text-gray-400 hover:text-gray-200'
          )}
        >
          <AnthropicIcon />
          Claude
        </button>
        <button
          onClick={() => switchTo('ollama')}
          disabled={mutation.isPending}
          className={clsx(
            'flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition-colors',
            !isAnthropic
              ? 'bg-bg-card text-white shadow'
              : 'text-gray-400 hover:text-gray-200'
          )}
        >
          <OllamaIcon />
          Ollama
        </button>
      </div>

      {/* Model selector — only shown when Ollama is active */}
      {!isAnthropic && (
        <div className="flex items-center gap-1.5">
          <select
            value={data.model}
            onChange={(e) => mutation.mutate({ provider: 'ollama', model: e.target.value })}
            disabled={mutation.isPending}
            className="rounded-md border border-bg-border bg-bg-card px-2 py-1.5 text-xs text-white focus:border-accent focus:outline-none"
          >
            {data.suggested_ollama_models.map((m) => (
              <option key={m} value={m}>{m}</option>
            ))}
          </select>
          {/* Custom model input */}
          <input
            type="text"
            value={ollamaModel}
            onChange={(e) => setOllamaModel(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && ollamaModel.trim()) {
                mutation.mutate({ provider: 'ollama', model: ollamaModel.trim() })
                setOllamaModel('')
              }
            }}
            placeholder="custom model…"
            className="w-32 rounded-md border border-bg-border bg-bg-card px-2 py-1.5 text-xs text-white placeholder-gray-600 focus:border-accent focus:outline-none"
          />
        </div>
      )}

      {/* Active model badge */}
      <span className="text-xs text-gray-500">
        {isAnthropic ? 'claude-sonnet-4-6' : data.model}
      </span>

      {mutation.isPending && (
        <span className="text-xs text-gray-500 animate-pulse">Saving…</span>
      )}
      {mutation.isError && (
        <span className="text-xs text-status-error">Failed to save</span>
      )}
    </div>
  )
}

function AnthropicIcon() {
  return (
    <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
      <path d="M13.827 3.52h3.603L24 20h-3.603l-6.57-16.48zm-7.258 0h3.767L16.906 20h-3.674l-1.343-3.461H5.017L3.674 20H0L6.57 3.52zm4.132 9.959L8.453 7.687 6.205 13.479h4.496z" />
    </svg>
  )
}

function OllamaIcon() {
  return (
    <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 3c1.66 0 3 1.34 3 3s-1.34 3-3 3-3-1.34-3-3 1.34-3 3-3zm0 14.2c-2.5 0-4.71-1.28-6-3.22.03-1.99 4-3.08 6-3.08 1.99 0 5.97 1.09 6 3.08-1.29 1.94-3.5 3.22-6 3.22z" />
    </svg>
  )
}
