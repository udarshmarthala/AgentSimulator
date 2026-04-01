import { apiPostBlob } from './client'
import type { ExportReportRequest } from './types'

export const exportReport = (req: ExportReportRequest): Promise<Blob> =>
  apiPostBlob('/reports/export', req)

export const downloadReport = async (
  req: ExportReportRequest,
  filename = `agentsim-report-${req.run_id}.pdf`
): Promise<void> => {
  const blob = await exportReport(req)
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  // Always revoke to avoid memory leak
  URL.revokeObjectURL(url)
}
