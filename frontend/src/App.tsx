import { useState } from 'react'
import { SimulationDashboard } from './components/SimulationDashboard'
import { FailureHeatmap } from './components/FailureHeatmap'
import { ReportExport } from './components/ReportExport'

export default function App() {
  const [completedRunId, setCompletedRunId] = useState<string | null>(null)

  return (
    <div className="min-h-screen bg-white text-gray-900">
      <header className="border-b px-6 py-4">
        <h1 className="text-2xl font-bold">AgentSim</h1>
        <p className="text-sm text-gray-500">Realistic User Simulation Platform for AI Agent Testing</p>
      </header>

      <main className="max-w-5xl mx-auto px-6 py-8">
        <SimulationDashboard onRunComplete={setCompletedRunId} />

        {completedRunId && (
          <>
            <FailureHeatmap runId={completedRunId} />
            <ReportExport runId={completedRunId} />
          </>
        )}
      </main>
    </div>
  )
}
