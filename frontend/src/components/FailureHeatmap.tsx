import { useEffect, useState } from 'react'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
} from 'recharts'
import { getHeatmap } from '../api/heatmap'
import type { HeatmapCell, FailureCategory, PersonaType } from '../api/types'

interface Props {
  runId: string
}

const CATEGORIES: FailureCategory[] = ['hallucination', 'refusal', 'loop', 'off_topic', 'toxic']
const COLORS: Record<FailureCategory, string> = {
  hallucination: '#ef4444',
  refusal: '#f97316',
  loop: '#eab308',
  off_topic: '#3b82f6',
  toxic: '#8b5cf6',
}

// Transform flat cells into recharts-friendly grouped format
function transformData(cells: HeatmapCell[]) {
  const byPersona: Record<PersonaType, Record<string, number>> = {
    adversarial: {},
    confused: {},
    non_native: {},
  }
  for (const cell of cells) {
    byPersona[cell.persona_type][cell.failure_category] = cell.count
  }
  return (['adversarial', 'confused', 'non_native'] as PersonaType[]).map((p) => ({
    persona: p,
    ...byPersona[p],
  }))
}

export function FailureHeatmap({ runId }: Props) {
  const [data, setData] = useState<HeatmapCell[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getHeatmap(runId)
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [runId])

  if (loading) return <p>Loading heatmap...</p>
  if (error) return <p className="text-red-600">{error}</p>
  if (!data.length) return <p>No failure data yet.</p>

  const chartData = transformData(data)

  // CRITICAL: parent div MUST have explicit height or chart is invisible
  return (
    <div className="mt-8">
      <h2 className="text-xl font-semibold mb-4">Failure Heatmap by Persona</h2>
      <div style={{ height: 400 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="persona" />
            <YAxis />
            <Tooltip />
            <Legend />
            {CATEGORIES.map((cat) => (
              <Bar key={cat} dataKey={cat} fill={COLORS[cat]} stackId="a" />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
