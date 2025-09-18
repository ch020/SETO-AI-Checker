import { Routes, Route, Navigate, Link, useLocation } from 'react-router-dom'
import { useAuth } from './auth'
import Dashboard from './pages/Dashboard'
import DocumentPage from './pages/Document'
import Login from './pages/Login'
import Admin from './pages/Admin'

function Nav() {
  const { user } = useAuth()
  const loginUrl = import.meta.env.VITE_DISCORD_LOGIN as string
  return (
    <header className="border-b bg-white">
      <div className="mx-auto max-w-5xl px-4 py-3 flex items-center justify-between">
        <Link to="/" className="font-bold text-lg">SETO AI Checker</Link>
        <nav className="flex gap-4 items-center">
          {user?.is_admin && <Link to="/admin" className="text-sm text-gray-700">Admin</Link>}
          {!user ? (
            <a href={loginUrl} className="bg-black text-white px-3 py-1.5 rounded text-sm">Login with Discord</a>
          ) : (
            <span className="text-sm text-gray-600">Hi {user.discord_username || user.discord_id}</span>
          )}
        </nav>
      </div>
    </header>
  )
}

function Protected({ children }: { children: JSX.Element }) {
  const { user, loading } = useAuth()
  const loc = useLocation()
  if (loading) return <div className="p-6">Loading…</div>
  if (!user) return <Navigate to="/login" state={{ from: loc }} replace />
  return children
}

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Nav />
      <main className="mx-auto max-w-5xl px-4 py-6">
        <Routes>
          <Route path="/" element={<Protected><Dashboard/></Protected>} />
          <Route path="/doc/:id" element={<Protected><DocumentPage/></Protected>} />
          <Route path="/admin" element={<Protected><Admin/></Protected>} />
          <Route path="/login" element={<Login/>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  )
}
