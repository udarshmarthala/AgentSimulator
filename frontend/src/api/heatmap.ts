import { apiGet } from './client'
import type { HeatmapCell } from './types'

export const getHeatmap = (runId: string) =>
  apiGet<HeatmapCell[]>(`/simulations/${runId}/heatmap`)
