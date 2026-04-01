import { useState } from 'react'
import { downloadReport } from '../api/reports'

interface Props {
  runId: string
}

export function ReportExport({ runId }: Props) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [includeHeatmap, setIncludeHeatmap] = useState(true)
  const [includeRedteam, setIncludeRedteam] = useState(true)

  const handleExport = async () => {
    setLoading(true)
    setError(null)
    try {
      await downloadReport({
        run_id: runId,
        include_heatmap: includeHeatmap,
        include_redteam: includeRedteam,
      })
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Export failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mt-8 p-4 border rounded">
      <h2 className="text-xl font-semibold mb-4">Export PDF Report</h2>

      <div className="space-y-2 mb-4">
        <label className="flex items-center gap-2">
          <input
            type="checkbox"
            checked={includeHeatmap}
            onChange={(e) => setIncludeHeatmap(e.target.checked)}
          />
          Include failure heatmap
        </label>
        <label className="flex items-center gap-2">
          <input
            type="checkbox"
            checked={includeRedteam}
            onChange={(e) => setIncludeRedteam(e.target.checked)}
          />
          Include red-team results
        </label>
      </div>

      <button
        onClick={handleExport}
        disabled={loading}
        className="bg-green-600 text-white px-6 py-2 rounded disabled:opacity-50"
      >
        {loading ? 'Generating PDF (3-5s)...' : 'Export PDF Report'}
      </button>

      {error && <p className="text-red-600 mt-2">{error}</p>}
    </div>
  )
}
