import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Tickets, X } from 'lucide-react'
import type { Payment } from './api/types'
import { api, message } from './api/client'

export const euro = (value: string | number) =>
  new Intl.NumberFormat('en-IE', { style: 'currency', currency: 'EUR' }).format(Number(value))

// MySQL DATETIME values already represent Rome wall time. Never shift them to the viewer's zone.
export const clock = (start: string) => start.slice(11, 16)
export const day = (start: string) =>
  new Date(start.slice(0, 10) + 'T12:00:00Z').toLocaleDateString('en-GB',
    { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })

export function Brand() {
  return <div className="brand"><Tickets size={37} strokeWidth={2.25} />CineRoma</div>
}

export function cardName(card: Payment) {
  return (card.payment_type === 'credit_card' ? 'Credit' : 'Debit') + ' card ' + card.masked_number
}

export function Modal({ title, children, close, busy }: {
  title: string; children: ReactNode; close: () => void; busy: boolean
}) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const dialog = ref.current!
    dialog.showModal()
    return () => dialog.close()
  }, [])
  return <dialog ref={ref} aria-labelledby="modal-title"
    onCancel={event => { event.preventDefault(); if (!busy) close() }}>
    <div className="heading">
      <h2 id="modal-title">{title}</h2>
      <button className="icon" aria-label="Close" disabled={busy} onClick={close}><X /></button>
    </div>
    {children}
  </dialog>
}

export function Poster({ id }: { id: number }) {
  // The local illustration sheet follows the eight catalog IDs in sql/data.sql.
  if (id < 1 || id > 8) return <div className="poster fallback" />
  const x = ((id - 1) % 4) * 100 / 3
  const y = id > 4 ? 100 : 0
  return <div className="poster"><div style={{ backgroundPosition: x + '% ' + y + '%' }} /></div>
}

export function useData<T>(path: string) {
  const [result, setResult] = useState<{ path: string; data?: T; error?: string }>()
  const [revision, setRevision] = useState(0)
  useEffect(() => {
    const controller = new AbortController()
    api.get<T>(path, { signal: controller.signal })
      .then(({ data }) => setResult({ path, data }))
      .catch(error => {
        if (!controller.signal.aborted) setResult({ path, error: message(error) })
      })
    return () => controller.abort()
  }, [path, revision])
  return {
    data: result?.path === path ? result.data : undefined,
    previousData: result?.data,
    error: result?.path === path ? result.error : undefined,
    reload: () => setRevision(n => n + 1),
  }
}

export function Status({ error, retry }: { error?: string; retry: () => void }) {
  return error
    ? <div role="alert">{error} <button className="link" onClick={retry}>Try again</button></div>
    : <p role="status">Loading…</p>
}
