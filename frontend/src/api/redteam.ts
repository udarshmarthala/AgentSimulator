import { apiGet, apiPost } from './client'
import type { RedTeamProbe } from './types'

export const runRedTeam = (runId: string) =>
  apiPost<{ message: string; probes_queued: number }>(
    `/simulations/${runId}/redteam`,
    {}
  )

export const getRedTeamResults = (runId: string) =>
  apiGet<RedTeamProbe[]>(`/simulations/${runId}/redteam`)
