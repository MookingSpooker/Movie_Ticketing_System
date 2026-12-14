import { useState, type FormEvent } from 'react'
import { CreditCard, Ticket } from 'lucide-react'
import { api, message } from '../api/client'
import type { Payment, Purchase } from '../api/types'
import { cardName, clock, day, euro, Modal, Status, useData } from '../shared'

export function History() {
  const { data, error, reload } = useData<Purchase[]>('/purchases')
  return <>
    <div className="heading"><h1>My tickets</h1><p>Screening times in Rome</p></div>
    {!data ? <Status error={error} retry={reload} /> : !data.length ? <p>No purchases yet.</p> :
      <div className="panel">
        {data.map(p => <article className="record" key={p.purchase_id}>
          <Ticket />
          <div className="grow">
            <small>Receipt #{p.purchase_id}</small>
            <h3>{p.title}</h3>
            <p>{day(p.starts_at)} · {clock(p.starts_at)} · Theater {p.theater_id} · {p.screening_language}</p>
          </div>
          <div className="amount">
            <strong>{euro(p.total_amount)}</strong>
            <small>{p.ticket_quantity} {p.ticket_quantity === 1 ? 'ticket' : 'tickets'}</small>
          </div>
        </article>)}
      </div>}
  </>
}

export function Payments() {
  const { data, error, reload } = useData<Payment[]>('/payment-methods')
  const [selected, setSelected] = useState<Payment>()
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState('')

  async function change(form?: HTMLFormElement) {
    setBusy(true)
    setFailure('')
    setNotice('')
    try {
      if (form) {
        await api.post('/payment-methods', Object.fromEntries(new FormData(form)))
        form.reset()
        setNotice('Payment method added.')
      } else if (selected) {
        await api.post('/payment-methods/' + selected.id + '/deactivate')
        setSelected(undefined)
        setNotice('Payment method deactivated.')
      }
      reload()
    } catch (reason) {
      setFailure(message(reason))
    } finally {
      setBusy(false)
    }
  }

  function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    change(event.currentTarget)
  }

  return <>
    <div className="heading"><h1>Payment methods</h1></div>
    <div className="columns">
      <section>
        <h2>Saved cards</h2>
        {notice && <p role="status">{notice}</p>}
        {!data ? <Status error={error} retry={reload} /> : !data.length ? <p>No saved cards yet.</p> :
          <div className="panel">
            {data.map(card => <div className="record" key={card.id}>
              <CreditCard />
              <div className="grow"><strong>{cardName(card)}</strong>
                <small>#{card.id} · {card.active ? 'Active' : 'Inactive'}</small></div>
              {card.active && <button className="link" disabled={busy}
                onClick={() => { setSelected(card); setFailure('') }}>Deactivate</button>}
            </div>)}
          </div>}
      </section>
      <form className="stack panel padded" onSubmit={add} autoComplete="off">
        <h2>Add a demo card</h2>
        <p>Use fictional details only.</p>
        <label>Payment type
          <select name="payment_type">
            <option value="credit_card">Credit card</option>
            <option value="debit_card">Debit card</option>
          </select>
        </label>
        <label>Four fictional digits
          <input name="last_four" required inputMode="numeric" pattern="[0-9]{4}" maxLength={4} placeholder="0000" />
        </label>
        <label>Fictional billing address
          <input name="billing_address" required maxLength={255} placeholder="1 Test Street" />
        </label>
        {failure && !selected && <div role="alert">{failure}</div>}
        <button className="primary" disabled={busy}>Add card</button>
      </form>
    </div>
    {selected && <Modal title="Deactivate card?" busy={busy}
      close={() => { setSelected(undefined); setFailure('') }}>
      <div className="stack">
        <p>{cardName(selected)} will no longer be available for booking. Previous purchases will stay in My tickets.</p>
        {failure && <div role="alert">{failure}</div>}
        <button className="primary" disabled={busy} onClick={() => change()}>Confirm deactivation</button>
      </div>
    </Modal>}
  </>
}
