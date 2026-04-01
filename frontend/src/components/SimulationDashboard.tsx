import { useState } from 'react'
import { createSimulation, streamSimulation } from '../api/simulations'
import type { SimulationRun, SimProgressEvent, PersonaMix } from '../api/types'

interface Props {
  onRunComplete: (runId: string) => void
}

const DEFAULT_MIX: PersonaMix = { adversarial: 40, confused: 40, non_native: 20 }

export function SimulationDashboard({ onRunComplete }: Props) {
  const [agentUrl, setAgentUrl] = useState('')
  const [agentName, setAgentName] = useState('')
  const [totalUsers, setTotalUsers] = useState(100)
  const [personaMix, setPersonaMix] = useState<PersonaMix>(DEFAULT_MIX)
  const [run, setRun] = useState<SimulationRun | null>(null)
  const [progress, setProgress] = useState<SimProgressEvent | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const handleStart = async () => {
    setLoading(true)
    setError(null)
    try {
      const newRun = await createSimulation({
        agent_url: agentUrl,
        agent_name: agentName || undefined,
        total_users: totalUsers,
        persona_mix: personaMix,
      })
      setRun(newRun)

      // SSE stream — cleanup on unmount or completion
      const es = streamSimulation(newRun.id)
      es.onmessage = (e) => {
        const event: SimProgressEvent = JSON.parse(e.data)
        setProgress(event)
        if (event.type === 'complete') {
          es.close()
          onRunComplete(newRun.id)
          setLoading(false)
        }
      }
      es.onerror = () => {
        es.close()
        setError('Stream connection lost. Check if simulation is still running.')
        setLoading(false)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start simulation')
      setLoading(false)
    }
  }

  // TODO: implement full form UI with TailwindCSS
  // persona mix sliders must sum to 100
  // show live progress bar during simulation
  // show status pill: pending → running → classifying → done

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">AgentSim — Simulation Dashboard</h1>

      {/* Config form — implement full UI */}
      <div className="space-y-4">
        <input
          value={agentUrl}
          onChange={(e) => setAgentUrl(e.target.value)}
          placeholder="Target agent URL (e.g. http://localhost:8001/chat)"
          className="w-full border rounded px-3 py-2"
        />
        <input
          value={agentName}
          onChange={(e) => setAgentName(e.target.value)}
          placeholder="Agent name (optional)"
          className="w-full border rounded px-3 py-2"
        />
        <input
          type="number"
          value={totalUsers}
          onChange={(e) => setTotalUsers(Number(e.target.value))}
          min={1}
          max={500}
          className="w-full border rounded px-3 py-2"
        />

        <button
          onClick={handleStart}
          disabled={loading || !agentUrl}
          className="bg-blue-600 text-white px-6 py-2 rounded disabled:opacity-50"
        >
          {loading ? 'Running...' : 'Start Simulation'}
        </button>
      </div>

      {error && <p className="text-red-600 mt-4">{error}</p>}

      {progress && (
        <div className="mt-6 p-4 bg-gray-50 rounded">
          <p>Progress: {progress.completed}/{progress.total} users</p>
          <p>Failures detected: {progress.failure_count}</p>
          <div className="w-full bg-gray-200 rounded h-2 mt-2">
            <div
              className="bg-blue-600 h-2 rounded"
              style={{ width: `${(progress.completed / progress.total) * 100}%` }}
            />
          </div>
        </div>
      )}
    </div>
  )
}
