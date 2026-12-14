import { useState, type FormEvent } from 'react'
import { ArrowRight, LockKeyhole, Mail, MapPin } from 'lucide-react'
import { api, message } from '../api/client'
import type { User } from '../api/types'
import { Brand } from '../shared'

export function Login({ onLogin }: { onLogin: (user: User) => void }) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    setBusy(true)
    setError('')
    try {
      const credentials = Object.fromEntries(new FormData(form))
      const { data } = await api.post<User>('/login', credentials)
      onLogin(data)
    } catch (reason) {
      setError(message(reason))
    } finally {
      setBusy(false)
    }
  }

  return <main className="login">
    <section>
      <Brand />
      <form className="stack" onSubmit={submit}>
        <div>
          <h1>Welcome back</h1>
          <p>Sign in with your cinema demo account.</p>
        </div>
        <label>Email address
          <span className="field"><Mail /><input name="email" type="email" required
            maxLength={254} autoComplete="username" placeholder="you@example.test" /></span>
        </label>
        <label>Password
          <span className="field"><LockKeyhole /><input name="password" type="password" required
            maxLength={255} autoComplete="current-password" placeholder="Enter your password" /></span>
        </label>
        {error && <div role="alert">{error}</div>}
        <button className="primary" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}<ArrowRight /></button>
        <small>Use the demo credentials in the project README.</small>
      </form>
      <div className="location"><MapPin /> Rome, Italy</div>
    </section>
    <div className="cinema" />
  </main>
}
