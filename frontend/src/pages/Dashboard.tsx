import { useEffect, useState } from 'react'
import { endpoints } from '../api'
import { Link } from 'react-router-dom'

type Doc = { id:number; original_filename:string; created_at:string; status:string; delete_after:string; }
export default function Dashboard(){
  const [docs, setDocs] = useState<Doc[]>([])
  const [bal, setBal] = useState<number>(0)
  useEffect(() => {
    endpoints.documents().then(setDocs).catch(()=>{})
    endpoints.balance().then((b)=> setBal(b.balance||0)).catch(()=>{})
  },[])
  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow p-4 flex items-center justify-between">
        <div>
          <div className="text-sm text-gray-500">Tokens</div>
          <div className="text-2xl font-bold">{bal}</div>
        </div>
        <a className="text-sm underline" href="/pricing">Buy more (coming soon)</a>
      </div>

      <div className="bg-white rounded-lg shadow">
        <div className="px-4 py-3 border-b font-semibold">Your Documents</div>
        <div className="divide-y">
          {docs.length === 0 && <div className="p-4 text-sm text-gray-600">No uploads yet. Use Discord or the API.</div>}
          {docs.map(d => (
            <div key={d.id} className="p-4 flex items-center justify-between">
              <div>
                <div className="font-medium">{d.original_filename}</div>
                <div className="text-xs text-gray-500">Uploaded {new Date(d.created_at).toLocaleString()} · Deletes {new Date(d.delete_after).toLocaleDateString()}</div>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-xs px-2 py-1 bg-gray-100 rounded">{d.status}</span>
                <Link to={`/doc/${d.id}`} className="text-sm underline">Open</Link>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
