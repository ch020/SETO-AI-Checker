import { useAuth } from '../auth'
import { useState } from 'react'
import { api, endpoints } from '../api'

export default function Admin(){
  const { user } = useAuth()
  const [uid, setUid] = useState<number>(user?.id || 0)
  const [delta, setDelta] = useState<number>(10)
  const [reason, setReason] = useState('grant')

  const grant = async () => {
    try {
      await api(`/stripe/admin/users/${uid}/tokens?delta=${delta}&reason=${encodeURIComponent(reason)}`, { method:'POST' })
      alert('Updated.')
    } catch(e:any) { alert(e.message) }
  }
  if(!user?.is_admin) return <div>Not authorized.</div>
  return (
    <div className="max-w-md bg-white p-4 rounded-lg shadow">
      <div className="font-semibold mb-3">Admin – Adjust Tokens</div>
      <div className="space-y-3">
        <label className="block text-sm">User ID
          <input className="border rounded px-2 py-1 w-full" value={uid} onChange={e=>setUid(Number(e.target.value))}/>
        </label>
        <label className="block text-sm">Delta
          <input className="border rounded px-2 py-1 w-full" value={delta} onChange={e=>setDelta(Number(e.target.value))}/>
        </label>
        <label className="block text-sm">Reason
          <input className="border rounded px-2 py-1 w-full" value={reason} onChange={e=>setReason(e.target.value)}/>
        </label>
        <button onClick={grant} className="bg-black text-white px-4 py-2 rounded">Apply</button>
      </div>
    </div>
  )
}
