import { useState, type FormEvent } from 'react'
import { Clock3, Search } from 'lucide-react'
import type { Results, Screening } from '../api/types'
import { Booking } from './Booking'
import { clock, day, euro, Poster, Status, useData } from '../shared'

export function Browse() {
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState<Screening>()
  const { data, previousData, error, reload } = useData<Results>('/screenings' + query)
  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const params = new URLSearchParams()
    new FormData(event.currentTarget).forEach((value, key) => {
      if (value) params.set(key, String(value))
    })
    const next = params.size ? '?' + params : ''
    if (query === next) reload()
    else setQuery(next)
  }

  const rows = data?.screenings ?? []
  const ordered = [...rows.filter(s => s.sales_open), ...rows.filter(s => !s.sales_open)]
  return <>
    <div className="heading">
      <h1>Screenings</h1><span className="location"><Clock3 /> Rome local time</span>
    </div>
    <form className="filters" onSubmit={search} onReset={() => setQuery('')}>
      <label>Movie title<input name="title" placeholder="Search movies" maxLength={255} /></label>
      <label>Genre<select name="genre"><option value="">All genres</option>
        {previousData?.genres.map(g => <option key={g}>{g}</option>)}</select></label>
      <label>Language<select name="language"><option value="">All languages</option>
        {previousData?.languages.map(l => <option key={l}>{l}</option>)}</select></label>
      <label>Date<input name="date" type="date" /></label>
      <label>Time<input name="time" type="time" /></label>
      <button className="primary"><Search />Search</button>
      <button className="link" type="reset">Clear</button>
    </form>
    {!data ? <Status error={error} retry={reload} /> : <>
      <p className="count">{rows.length} {rows.length === 1 ? 'screening' : 'screenings'}</p>
      {!rows.length && <h2>No matches. Try clearing a filter.</h2>}
      <div className="shows">
        {ordered.map(s => <article className="show" key={s.screening_id}>
          <Poster id={s.movie_id} />
          <div className="show-info">
            <div className="show-time">{day(s.starts_at)} · {clock(s.starts_at)}</div>
            <h2>{s.title}</h2>
            {s.genres?.length > 0 && <ul className="movie-genres" aria-label="Genres">
              {s.genres.map(genre => <li key={genre} data-genre={genre}>{genre}</li>)}
            </ul>}
            {s.description && <p className="movie-description">{s.description}</p>}
            <p>Theater {s.theater_id} · {s.screening_language}</p>
            <p className="equipment">{s.supports_3d ? '3D' : '2D'} · {s.enhanced_sound ? 'Enhanced sound' : 'Standard sound'}</p>
            <div className="buy">
              <div><strong>{euro(s.unit_price)}</strong><span className="per-ticket"> / ticket</span>
                <small>{s.available_seats} {s.available_seats === 1 ? 'seat' : 'seats'} left</small>
              </div>
              {s.sales_open && s.available_seats > 0
                ? <button className="primary" onClick={() => setSelected(s)}>Buy tickets</button>
                : <span>{s.sales_open ? 'Sold out' : 'Sales closed'}</span>}
            </div>
          </div>
        </article>)}
      </div>
    </>}
    {selected && <Booking show={selected} close={() => { setSelected(undefined); reload() }} />}
  </>
}
