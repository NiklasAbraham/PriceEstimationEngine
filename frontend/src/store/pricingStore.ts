import { create } from 'zustand'
import type { AutoCorrection, PriceResult, ProductProfile, RunStatus } from '@/types/api'
import type { SSEStageUpdate } from '@/types/sse'

export interface SessionHistoryItem {
  run_id: string
  query: string
  status: RunStatus
  created_at: string
}

interface PricingState {
  currentRunId: string | null
  currentStatus: RunStatus | null
  currentStage: SSEStageUpdate['stage'] | null
  profile: ProductProfile | null
  autoCorrections: AutoCorrection[]
  valueDrivers: string[]
  missingDetails: string[]
  priceResult: PriceResult | null
  sessionHistory: SessionHistoryItem[]

  setRunId: (id: string) => void
  setStatus: (status: RunStatus) => void
  setStageUpdate: (stage: SSEStageUpdate['stage'], status: SSEStageUpdate['status']) => void
  setProfile: (profile: ProductProfile, corrections: AutoCorrection[], drivers: string[], missing: string[]) => void
  setPriceResult: (result: PriceResult) => void
  addToHistory: (item: SessionHistoryItem) => void
  updateHistoryStatus: (runId: string, status: RunStatus) => void
  reset: () => void
}

export const usePricingStore = create<PricingState>((set) => ({
  currentRunId: null,
  currentStatus: null,
  currentStage: null,
  profile: null,
  autoCorrections: [],
  valueDrivers: [],
  missingDetails: [],
  priceResult: null,
  sessionHistory: [],

  setRunId: (id) => set({ currentRunId: id }),
  setStatus: (status) => set({ currentStatus: status }),
  setStageUpdate: (stage, status) => set({ currentStage: stage }),
  setProfile: (profile, autoCorrections, valueDrivers, missingDetails) =>
    set({ profile, autoCorrections, valueDrivers, missingDetails }),
  setPriceResult: (priceResult) => set({ priceResult }),
  addToHistory: (item) => set((s) => ({ sessionHistory: [item, ...s.sessionHistory] })),
  updateHistoryStatus: (runId, status) =>
    set((s) => ({
      sessionHistory: s.sessionHistory.map((h) => (h.run_id === runId ? { ...h, status } : h)),
    })),
  reset: () =>
    set({
      currentRunId: null,
      currentStatus: null,
      currentStage: null,
      profile: null,
      autoCorrections: [],
      valueDrivers: [],
      missingDetails: [],
      priceResult: null,
    }),
}))
