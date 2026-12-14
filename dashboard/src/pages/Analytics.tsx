import { useState, type FormEvent } from 'react'
import type { Occupancy, Revenue } from '../api/types'
import { euro, Status, useData } from '../shared'

export function Analytics() {
  const [threshold, setThreshold] = useState(15)
  const revenue = useData<Revenue[]>('/admin/revenue')
  const occupancy = useData<Occupancy[]>('/admin/occupancy?threshold=' + threshold)

  function apply(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const next = Number(new FormData(event.currentTarget).get('threshold'))
    if (next === threshold) occupancy.reload()
    else setThreshold(next)
  }

  return <>
    <div className="heading"><h1>Analytics</h1><p>All screening dates</p></div>
    <section>
      <h2>Revenue by movie</h2>
      {!revenue.data ? <Status error={revenue.error} retry={revenue.reload} /> :
        <div className="panel table-scroll">
          <table aria-label="Revenue by movie">
            <thead><tr><th>Movie</th><th>Tickets sold</th><th>Revenue</th></tr></thead>
            <tbody>{revenue.data.map((r, i) => <tr key={i}>
              <td><strong>{r.title}</strong></td><td>{r.tickets_sold}</td><td>{euro(r.revenue)}</td>
            </tr>)}</tbody>
          </table>
        </div>}
    </section>
    <section>
      <h2>Occupancy by movie</h2>
      <form className="toolbar" onSubmit={apply}>
        <label>Occupancy above (%)
          <input type="number" name="threshold" min="0" max="100" step="0.01" required defaultValue="15" />
        </label>
        <button>Apply</button>
      </form>
      {!occupancy.data ? <Status error={occupancy.error} retry={occupancy.reload} /> :
        !occupancy.data.length ? <p>No movies above {threshold}% occupancy.</p> :
        <div className="panel table-scroll">
          <table aria-label={'Occupancy above ' + threshold + '%'}>
            <thead><tr><th>Movie</th><th>Screenings</th><th>Sold / capacity</th><th>Occupancy</th></tr></thead>
            <tbody>{occupancy.data.map(r => <tr key={r.movie_id}>
              <td><strong>{r.title}</strong></td><td>{r.screening_count}</td>
              <td>{r.tickets_sold} / {r.total_capacity}</td><td>{r.occupancy_percent}%</td>
            </tr>)}</tbody>
          </table>
        </div>}
    </section>
  </>
}
