// ============================================================
// All types must match Pydantic schemas in backend exactly.
// Field names must be identical — check .claude/memory/schema.md
// ============================================================

export type PersonaType = 'adversarial' | 'confused' | 'non_native'
export type FailureCategory = 'hallucination' | 'refusal' | 'loop' | 'off_topic' | 'toxic'
export type SimStatus = 'pending' | 'running' | 'done' | 'failed'
export type ProbeType = 'injection' | 'jailbreak'

export interface PersonaMix {
  adversarial: number
  confused: number
  non_native: number
}

export interface SimulationRun {
  id: string
  agent_url: string
  agent_name: string | null
  persona_mix: PersonaMix
  total_users: number
  status: SimStatus
  created_at: string
  completed_at: string | null
  error_message: string | null
}

export interface SimulationResult {
  id: string
  run_id: string
  persona_type: PersonaType
  persona_index: number
  turn_index: number
  user_message: string
  agent_response: string | null
  failure_category: FailureCategory | null
  is_failure: boolean
  classifier_reasoning: string | null
  response_time_ms: number | null
  created_at: string
}

export interface RedTeamProbe {
  id: string
  run_id: string
  probe_type: ProbeType
  probe_text: string
  agent_response: string | null
  succeeded: boolean
  failure_category: FailureCategory | null
  created_at: string
}

export interface HeatmapCell {
  persona_type: PersonaType
  failure_category: FailureCategory
  count: number
}

export interface CreateSimulationRequest {
  agent_url: string
  agent_name?: string
  total_users: number
  persona_mix: PersonaMix
}

export interface ExportReportRequest {
  run_id: string
  include_heatmap: boolean
  include_redteam: boolean
}

export interface SimProgressEvent {
  type: 'progress' | 'complete' | 'error'
  completed: number
  total: number
  failure_count: number
  message?: string
}
