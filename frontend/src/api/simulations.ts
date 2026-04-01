import { apiGet, apiPost } from './client'
import type {
  SimulationRun,
  SimulationResult,
  CreateSimulationRequest,
} from './types'

export const createSimulation = (req: CreateSimulationRequest) =>
  apiPost<SimulationRun>('/simulations', req)

export const getSimulation = (id: string) =>
  apiGet<SimulationRun>(`/simulations/${id}`)

export const getSimulationFailures = (id: string, category?: string) => {
  const query = category ? `?category=${category}` : ''
  return apiGet<SimulationResult[]>(`/simulations/${id}/failures${query}`)
}

export const reclassify = (id: string) =>
  apiPost<{ message: string }>(`/simulations/${id}/reclassify`, {})

// SSE stream — returns EventSource, caller must close() on cleanup
export const streamSimulation = (id: string): EventSource =>
  new EventSource(`/api/simulations/${id}/stream`)
