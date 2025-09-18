import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { endpoints } from '../api'

type Doc = { id:number; original_filename:string; mime:string; size_bytes:number; status:string; created_at:string; delete_after:string }
type Analysis = { id:number; status:string; created_at:string; completed_at?:string|null; }
export default function DocumentPage(){
  const { id } = useParams()
  const docId = Number(id)
  const [doc, setDoc] = useState<Doc|undefined>()
  const [analyses, setAnalyses] = useState<Analysis[]>([])
  const [dialect, setDialect] = useState('en-GB')
  const [pii, setPII] = useState(false)
  const [web, setWeb] = useState(false)
  const [ai, setAI] = useState(true)
  const [starting, setStarting] = useState(false)

  const refresh = () => {
    endpoints.document(docId).then(setDoc).catch(()=>{})
    endpoints.analysesForDoc(docId).then(setAnalyses).catch(()=>{})
  }
  useEffect(() => { refresh(); }, [docId])

  const start = async () => {
    setStarting(true)
    const q = new URLSearchParams({ dialect, pii: String(pii), web: String(web), ai: String(ai) })
    try {
      await endpoints.startAnalysis(docId, q)
      refresh()
    } catch(e:any) { alert(e.message) }
    setStarting(false)
  }

  const openReport = async (aid:number) => {
    const a = await endpoints.analysis(aid)
    const url = a?.scores_json?.report_url
    if(url) window.open(url, '_blank')
    else alert('Report not ready')
  }

  return (
    <div className="space-y-6">
      {doc && (
        <div className="bg-white rounded-lg shadow p-4">
          <div className="font-semibold">{doc.original_filename}</div>
          <div className="text-xs text-gray-500">{doc.mime} · {(doc.size_bytes/1024).toFixed(1)} KB</div>
        </div>
      )}

      <div className="bg-white rounded-lg shadow p-4">
        <div className="font-semibold mb-3">Start a new analysis</div>
        <div className="grid grid-cols-2 gap-4">
          <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={ai} onChange={e=>setAI(e.target.checked)} /> AI-style</label>
          <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={web} onChange={e=>setWeb(e.target.checked)} /> Web overlap</label>
          <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={pii} onChange={e=>setPII(e.target.checked)} /> PII detection</label>
          <div className="text-sm">
            <div>Dialect</div>
            <select className="border rounded px-2 py-1" value={dialect} onChange={e=>setDialect(e.target.value)}>
              <option>en-GB</option>
              <option>en-US</option>
              <option>en-CA</option>
              <option>en-AU</option>
            </select>
          </div>
        </div>
        <button disabled={starting} onClick={start} className="mt-4 bg-black text-white px-4 py-2 rounded">
          {starting ? 'Queuing…' : 'Start analysis (uses 1 token)'}
        </button>
      </div>

      <div className="bg-white rounded-lg shadow">
        <div className="px-4 py-3 border-b font-semibold">Analyses</div>
        <div className="divide-y">
          {analyses.map(a => (
            <div key={a.id} className="p-4 flex items-center justify-between">
              <div>
                <div className="font-medium">#{a.id}</div>
                <div className="text-xs text-gray-500">Status: {a.status} · Created {new Date(a.created_at).toLocaleString()}</div>
              </div>
              <div className="flex gap-3">
                <button className="text-sm underline" onClick={()=>openReport(a.id)}>Open report</button>
              </div>
            </div>
          ))}
          {analyses.length===0 && <div className="p-4 text-sm text-gray-600">No analyses yet.</div>}
        </div>
      </div>
    </div>
  )
}
