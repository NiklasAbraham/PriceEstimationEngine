import { create } from 'zustand'
import type { PricingRunListItem } from '@/types/api'

interface AdminState {
  selectedRunId: string | null
  drawerOpen: boolean
  page: number
  search: string
  statusFilter: string

  selectRun: (id: string) => void
  closeDrawer: () => void
  setPage: (page: number) => void
  setSearch: (search: string) => void
  setStatusFilter: (status: string) => void
}

export const useAdminStore = create<AdminState>((set) => ({
  selectedRunId: null,
  drawerOpen: false,
  page: 1,
  search: '',
  statusFilter: '',

  selectRun: (id) => set({ selectedRunId: id, drawerOpen: true }),
  closeDrawer: () => set({ drawerOpen: false, selectedRunId: null }),
  setPage: (page) => set({ page }),
  setSearch: (search) => set({ search, page: 1 }),
  setStatusFilter: (statusFilter) => set({ statusFilter, page: 1 }),
}))
