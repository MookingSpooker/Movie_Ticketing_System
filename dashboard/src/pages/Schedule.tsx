import { useState, type FormEvent } from 'react'
import { Plus } from 'lucide-react'
import { api, message } from '../api/client'
import type { Options, Revenue, ScheduleRow } from '../api/types'
import { clock, day, euro, Modal, Status, useData } from '../shared'

function NewScreening({ date, close, saved }: {
  date: string; close: () => void; saved: (date: string) => void
}) {
  const { data, error, reload } = useData<Options>('/admin/options')
  const [movieId, selectMovie] = useState('')
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState('')
  const movie = data?.movies.find(m => m.id === Number(movieId))

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const date = String(form.get('date'))
    setBusy(true)
    setFailure('')
    try {
      await api.post('/admin/screenings', {
        movie_id: Number(movieId), theater_id: Number(form.get('theater')),
        language_id: Number(form.get('language')), date, time: form.get('time'),
      })
      saved(date)
    } catch (reason) {
      setFailure(message(reason))
    } finally {
      setBusy(false)
    }
  }

  return <Modal title="New screening" close={close} busy={busy}>
    {!data ? <Status error={error} retry={reload} /> :
      <form className="stack" onSubmit={submit}>
        <label>Movie
          <select value={movieId} required onChange={event => selectMovie(event.target.value)}>
            <option value="">Choose a movie</option>
            {data.movies.map(m => <option key={m.id} value={m.id}>{m.title} ({m.minutes} min)</option>)}
          </select>
        </label>
        <label>Language
          <select key={movieId} name="language" disabled={!movie} required>
            <option value="">{movie ? 'Choose a language' : 'Choose a movie first'}</option>
            {movie?.languages.map(l =>
              <option key={l.id} value={l.id}>{l.name}{l.original ? ' (original)' : ''}</option>)}
          </select>
        </label>
        <label>Theater
          <select name="theater" required>
            <option value="">Choose a theater</option>
            {data.theaters.map(t => <option key={t.id} value={t.id}>
              Theater {t.id} · {t.capacity} seats{t.supports_3d && ' · 3D'}{t.enhanced_sound && ' · Enhanced sound'}
            </option>)}
          </select>
        </label>
        <div className="pair">
          <label>Date<input type="date" name="date" defaultValue={date} required /></label>
          <label>Start time<input type="time" name="time" required /></label>
        </div>
        <small>Screenings must start in the future and fit within 10:00–23:59, Rome time.</small>
        {failure && <div role="alert">{failure}</div>}
        <button className="primary" disabled={busy}>{busy ? 'Saving…' : 'Create screening'}</button>
      </form>}
  </Modal>
}

export function Schedule() {
  const [date, setDate] = useState('')
  const [adding, setAdding] = useState(false)
  const [notice, setNotice] = useState('')
  const schedule = useData<ScheduleRow[]>('/admin/schedule?date=' + date)
  const sales = useData<Revenue[]>('/admin/revenue')
  const tickets = sales.data?.reduce((sum, r) => sum + r.tickets_sold, 0)
  const cents = sales.data?.reduce((sum, r) => sum + Math.round(Number(r.revenue) * 100), 0)
  const available = schedule.data?.reduce((sum, row) => sum + row.available_seats, 0)

  function saved(value: string) {
    setAdding(false)
    setDate(value)
    schedule.reload()
    setNotice('Screening added for ' + day(value) + '.')
  }

  return <>
    <div className="heading">
      <h1>Screening schedule</h1>
      <button className="primary" onClick={() => setAdding(true)}><Plus />New screening</button>
    </div>
    <div className="metrics panel">
      <div><small>Available seats · {date ? day(date) : 'all dates'}</small><strong>{available ?? '–'}</strong></div>
      <div><small>Tickets sold · all dates</small><strong>{tickets ?? '–'}</strong></div>
      <div><small>Revenue · all dates</small><strong>{cents === undefined ? '–' : euro(cents / 100)}</strong></div>
    </div>
    {sales.error && <Status error={sales.error} retry={sales.reload} />}
    <div className="toolbar">
      <label>Screening date<input type="date" value={date}
        onChange={event => { setNotice(''); setDate(event.target.value) }} /></label>
      <button className="link" onClick={() => { setDate(''); setNotice(''); schedule.reload() }}>All dates</button>
      <small>Rome local time</small>
    </div>
    {notice && <p role="status">{notice}</p>}
    {!schedule.data ? <Status error={schedule.error} retry={schedule.reload} /> :
      !schedule.data.length ? <p>No screenings scheduled for this date.</p> :
      <div className="panel table-scroll">
        <table aria-label="Screening schedule and remaining capacity">
          <thead><tr><th>Showtime</th><th>Movie</th><th>Theater</th><th>Sold / capacity</th><th>Available</th></tr></thead>
          <tbody>{schedule.data.map(s => <tr key={s.screening_id}>
            <td><strong>{clock(s.starts_at)} – {clock(s.ends_at)}</strong><small>{day(s.starts_at)}</small></td>
            <td><strong>{s.title}</strong><small>#{s.screening_id} · {s.language}</small></td>
            <td>Theater {s.theater_id}</td>
            <td>{s.tickets_sold} / {s.capacity}
              <progress aria-label="Tickets sold" value={s.tickets_sold} max={s.capacity} /></td>
            <td>{s.available_seats || <span className="sold">Sold out</span>}</td>
          </tr>)}</tbody>
        </table>
      </div>}
    {adding && <NewScreening date={date} close={() => setAdding(false)} saved={saved} />}
  </>
}
