import { useEffect, useState } from 'react'
import { LogOut } from 'lucide-react'
import { Navigate, NavLink, Route, Routes } from 'react-router-dom'
import { api, message } from './api/client'
import type { User } from './api/types'
import { Brand, Status } from './shared'
import { Login } from './pages/Login'
import { Browse } from './pages/Browse'
import { History, Payments } from './pages/Account'
import { Schedule } from './pages/Schedule'
import { Analytics } from './pages/Analytics'

export default function App() {
  const [user, setUser] = useState<User | null>()
  const [error, setError] = useState('')

  useEffect(() => {
    const id = api.interceptors.response.use(undefined, reason => {
      if (reason.response?.status === 401) setUser(null)
      return Promise.reject(reason)
    })
    api.get<User>('/session')
      .then(({ data }) => setUser(data))
      .catch(reason => {
        if (reason.response?.status !== 401) setError(message(reason))
      })
    return () => api.interceptors.response.eject(id)
  }, [])

  async function logout() {
    try {
      await api.post('/logout')
      setError('')
      setUser(null)
    } catch (reason) {
      setError(message(reason))
    }
  }

  if (user === undefined) return <main className="wrap"><Status error={error} retry={() => location.reload()} /></main>
  if (!user) return <Routes>
    <Route path="/login" element={<Login onLogin={setUser} />} />
    <Route path="*" element={<Navigate to="/login" replace />} />
  </Routes>

  const admin = user.role === 'administrator'
  const home = admin ? '/admin' : '/screenings'
  return <>
    <header>
      <div className="wrap bar">
        <Brand />
        <nav>
          <NavLink to={home} end>{admin ? 'Schedule' : 'Screenings'}</NavLink>
          {admin ? <NavLink to="/admin/analytics">Analytics</NavLink> : <>
            <NavLink to="/purchases">My tickets</NavLink>
            <NavLink to="/payments">Payment methods</NavLink>
          </>}
        </nav>
        <div className="account">
          <div>{user.name || 'Cinema'}<small>{user.role}</small></div>
          <button className="icon" aria-label="Sign out" title="Sign out" onClick={logout}><LogOut /></button>
        </div>
      </div>
    </header>
    <main className="wrap content" key={user.user_id}>
      {error && <div role="alert">{error}</div>}
      <Routes>
        <Route path={home} element={admin ? <Schedule /> : <Browse />} />
        {admin ? <Route path="/admin/analytics" element={<Analytics />} /> : <>
          <Route path="/purchases" element={<History />} />
          <Route path="/payments" element={<Payments />} />
        </>}
        <Route path="*" element={<Navigate to={home} replace />} />
      </Routes>
    </main>
  </>
}
