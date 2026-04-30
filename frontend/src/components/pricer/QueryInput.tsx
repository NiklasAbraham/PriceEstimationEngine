import { useState } from 'react'
import Button from '@/components/ui/Button'
import { usePricingRun } from '@/hooks/usePricingRun'

export default function QueryInput() {
  const [query, setQuery] = useState('')
  const { submit, isRunning, error } = usePricingRun()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!query.trim() || isRunning) return
    await submit(query.trim())
  }

  return (
    <div className="space-y-2">
      <form onSubmit={handleSubmit} className="flex gap-3">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="iPhone 15 pro black, battery 80% health, 1000 cycles"
          className="flex-1 rounded-lg border border-bg-border bg-bg-card px-4 py-3 text-sm text-white placeholder-gray-500 focus:border-accent focus:outline-none"
        />
        <Button type="submit" loading={isRunning} disabled={!query.trim()}>
          Price it
        </Button>
      </form>
      {error && (
        <p className="rounded-lg border border-status-error/30 bg-status-error/10 px-4 py-2 text-sm text-status-error">
          {error}
        </p>
      )}
    </div>
  )
}
