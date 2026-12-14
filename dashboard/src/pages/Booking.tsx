import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { api, message } from '../api/client'
import type { Payment, Receipt, Screening } from '../api/types'
import { cardName, clock, day, euro, Modal, Status, useData } from '../shared'

export function Booking({ show, close }: { show: Screening; close: () => void }) {
  const { data, error, reload } = useData<Payment[]>('/payment-methods')
  const [quantity, setQuantity] = useState('1')
  const [receipt, setReceipt] = useState<Receipt>()
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState('')
  const active = data?.filter(method => method.active)
  const estimate = Math.round(Number(show.unit_price) * 100) * Number(quantity) / 100

  async function purchase(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    setBusy(true)
    try {
      const result = await api.post<Receipt>('/purchases', {
        screening_id: show.screening_id,
        quantity: Number(quantity),
        payment_method_id: Number(form.get('method')),
      })
      setReceipt(result.data)
    } catch (reason) {
      setFailure(message(reason))
    } finally {
      setBusy(false)
    }
  }

  return <Modal title={receipt ? 'Purchase confirmed' : 'Buy tickets'} close={close} busy={busy}>
    <div className="summary">
      <h3>{show.title}</h3>
      <p>{day(show.starts_at)} · {clock(show.starts_at)} (Rome)</p>
      <p>Theater {show.theater_id} · {show.screening_language}</p>
    </div>
    {receipt ? <div className="stack" role="status">
      <div>Receipt #{receipt.purchase_id} · {receipt.ticket_quantity} × {euro(receipt.unit_price)}</div>
      <div className="total">Total paid <strong>{euro(receipt.total_amount)}</strong></div>
      <Link to="/purchases" className="primary">View my tickets</Link>
    </div> : failure ? <div className="stack">
      <div role="alert">{failure}</div>
      <button onClick={close}>Refresh screenings</button>
    </div> : !active ? <Status error={error} retry={reload} /> : !active.length ? <div className="stack">
      <p>You need an active demo card to buy tickets.</p>
      <Link to="/payments" className="primary">Add a payment method</Link>
    </div> : <form className="stack" onSubmit={purchase}>
      <label>Tickets at {euro(show.unit_price)} each
        <input type="number" min="1" max={show.available_seats} step="1" required
          value={quantity} onChange={event => setQuantity(event.target.value)} />
      </label>
      <label>Payment method
        <select name="method" required>
          {active.map(method => <option key={method.id} value={method.id}>{cardName(method)}</option>)}
        </select>
      </label>
      <div className="total">Total <strong>{euro(estimate)}</strong></div>
      <button className="primary" disabled={busy}>{busy ? 'Booking…' : 'Confirm purchase'}</button>
      <small>Demo payment only. All ticket purchases are final.</small>
    </form>}
  </Modal>
}
