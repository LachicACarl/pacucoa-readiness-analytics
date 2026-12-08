import { useState } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  CalendarDays,
  Check,
  ClipboardCheck,
  Clock3,
  Plus,
  Search,
  X,
} from 'lucide-react'

type CycleStatus = 'Upcoming' | 'In progress' | 'Completed'

interface AccreditationCycle {
  id: number
  name: string
  program: string
  agency: string
  level: string
  startDate: string
  endDate: string
  status: CycleStatus
}

interface AccreditationCyclesPageProps {
  onNavigate: (view: 'Programs') => void
}

function formatDate(value: string) {
  if (!value) return '—'
  return new Date(`${value}T00:00:00`).toLocaleDateString('en-PH', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

export default function AccreditationCyclesPage({ onNavigate }: AccreditationCyclesPageProps) {
  const [cycles, setCycles] = useState<AccreditationCycle[]>([])
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')
  const [showForm, setShowForm] = useState(false)
  const [name, setName] = useState('')
  const [program, setProgram] = useState('')
  const [agency, setAgency] = useState('')
  const [level, setLevel] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [status, setStatus] = useState<CycleStatus>('Upcoming')
  const [error, setError] = useState('')

  const filteredCycles = cycles.filter((cycle) => {
    const text = `${cycle.name} ${cycle.program} ${cycle.agency} ${cycle.level}`.toLowerCase()
    return text.includes(search.toLowerCase()) && (filter === 'All' || cycle.status === filter)
  })

  const upcoming = cycles.filter((cycle) => cycle.status === 'Upcoming').length
  const ongoing = cycles.filter((cycle) => cycle.status === 'In progress').length
  const completed = cycles.filter((cycle) => cycle.status === 'Completed').length

  function addCycle(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (!name.trim() || !program.trim() || !agency.trim() || !level.trim() || !startDate || !endDate) {
      setError('Please complete all required fields.')
      return
    }

    if (endDate < startDate) {
      setError('The end date cannot be earlier than the start date.')
      return
    }

    setCycles((current) => [
      ...current,
      {
        id: Date.now(),
        name: name.trim(),
        program: program.trim(),
        agency: agency.trim(),
        level: level.trim(),
        startDate,
        endDate,
        status,
      },
    ])

    setName('')
    setProgram('')
    setAgency('')
    setLevel('')
    setStartDate('')
    setEndDate('')
    setStatus('Upcoming')
    setError('')
    setShowForm(false)
  }

  function updateStatus(id: number, nextStatus: CycleStatus) {
    setCycles((current) =>
      current.map((cycle) => cycle.id === id ? { ...cycle, status: nextStatus } : cycle),
    )
  }

  return (
    <div className="cycles-page">
      <section className="cycles-heading">
        <div>
          <div className="cycles-eyebrow"><ClipboardCheck size={14} /> ACCREDITATION MANAGEMENT</div>
          <h1>Accreditation cycles</h1>
          <p>Plan, organize, and monitor accreditation activities and review schedules.</p>
        </div>
        <button className="cycles-primary-button" onClick={() => setShowForm(true)}>
          <Plus size={16} /> Create cycle
        </button>
      </section>

      <section className="cycles-banner">
        <div className="cycles-banner-icon"><CalendarDays size={20} /></div>
        <div>
          <strong>Keep accreditation activities organized</strong>
          <span>Record review schedules, program coverage, accrediting agencies, and cycle progress.</span>
        </div>
        <button onClick={() => onNavigate('Programs')}>View programs <ArrowRight size={14} /></button>
      </section>

      <section className="cycles-stats">
        <article className="cycles-stat-card">
          <span>Total cycles</span>
          <strong>{cycles.length}</strong>
          <small>Recorded in this session</small>
        </article>
        <article className="cycles-stat-card">
          <span>Upcoming</span>
          <strong>{upcoming}</strong>
          <small>Scheduled for review</small>
        </article>
        <article className="cycles-stat-card">
          <span>In progress</span>
          <strong>{ongoing}</strong>
          <small>Currently underway</small>
        </article>
        <article className="cycles-stat-card">
          <span>Completed</span>
          <strong>{completed}</strong>
          <small>Marked as completed</small>
        </article>
      </section>

      {showForm && (
        <section className="cycles-form-panel">
          <div className="cycles-panel-heading">
            <div>
              <h2>Create accreditation cycle</h2>
              <p>Provide the details for this accreditation activity.</p>
            </div>
            <button className="cycles-close-button" onClick={() => setShowForm(false)} aria-label="Close form">
              <X size={18} />
            </button>
          </div>

          <form onSubmit={addCycle}>
            <label>
              Cycle name *
              <input value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Initial accreditation review" required />
            </label>
            <label>
              Program *
              <input value={program} onChange={(e) => setProgram(e.target.value)} placeholder="Enter academic program" required />
            </label>
            <label>
              Accrediting agency *
              <input value={agency} onChange={(e) => setAgency(e.target.value)} placeholder="Enter accrediting agency" required />
            </label>
            <label>
              Accreditation level / type *
              <input value={level} onChange={(e) => setLevel(e.target.value)} placeholder="e.g. Level I, Preliminary Survey" required />
            </label>
            <label>
              Start date *
              <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} required />
            </label>
            <label>
              End date *
              <input type="date" value={endDate} min={startDate || undefined} onChange={(e) => setEndDate(e.target.value)} required />
            </label>
            <label>
              Status
              <select value={status} onChange={(e) => setStatus(e.target.value as CycleStatus)}>
                <option>Upcoming</option>
                <option>In progress</option>
                <option>Completed</option>
              </select>
            </label>

            {error && <p className="cycles-error" role="alert">{error}</p>}

            <div className="cycles-form-actions">
              <button type="button" className="cycles-secondary-button" onClick={() => setShowForm(false)}>Cancel</button>
              <button type="submit" className="cycles-primary-button"><Check size={15} /> Save cycle</button>
            </div>
          </form>
        </section>
      )}

      <section className="cycles-list-panel">
        <div className="cycles-panel-heading">
          <div>
            <h2>Accreditation schedule</h2>
            <p>Review and update the status of your accreditation cycles.</p>
          </div>
          <span className="cycles-record-count">{filteredCycles.length} records</span>
        </div>

        <div className="cycles-toolbar">
          <div className="cycles-search">
            <Search size={16} />
            <input
              aria-label="Search accreditation cycles"
              placeholder="Search cycles, programs, or agencies..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            {search && <button onClick={() => setSearch('')} aria-label="Clear search"><X size={14} /></button>}
          </div>
          <label className="cycles-filter">
            Status
            <select value={filter} onChange={(e) => setFilter(e.target.value)}>
              <option>All</option>
              <option>Upcoming</option>
              <option>In progress</option>
              <option>Completed</option>
            </select>
          </label>
        </div>

        {filteredCycles.length > 0 ? (
          <div className="cycles-table-wrap">
            <table className="cycles-table">
              <thead>
                <tr>
                  <th>CYCLE</th>
                  <th>PROGRAM</th>
                  <th>ACCREDITING AGENCY</th>
                  <th>REVIEW PERIOD</th>
                  <th>STATUS</th>
                  <th>UPDATE STATUS</th>
                </tr>
              </thead>
              <tbody>
                {filteredCycles.map((cycle) => (
                  <tr key={cycle.id}>
                    <td><strong>{cycle.name}</strong><small>{cycle.level}</small></td>
                    <td>{cycle.program}</td>
                    <td>{cycle.agency}</td>
                    <td>{formatDate(cycle.startDate)} – {formatDate(cycle.endDate)}</td>
                    <td><span className={`cycles-status ${cycle.status.toLowerCase().replace(' ', '-')}`}>{cycle.status}</span></td>
                    <td>
                      <select
                        className="cycles-row-select"
                        aria-label={`Update status for ${cycle.name}`}
                        value={cycle.status}
                        onChange={(e) => updateStatus(cycle.id, e.target.value as CycleStatus)}
                      >
                        <option>Upcoming</option>
                        <option>In progress</option>
                        <option>Completed</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="cycles-empty-state">
            <div className="cycles-empty-icon"><ClipboardCheck size={24} /></div>
            <strong>{search || filter !== 'All' ? 'No matching cycles found' : 'No accreditation cycles yet'}</strong>
            <span>
              {search || filter !== 'All'
                ? 'Try another search term or status filter.'
                : 'Create an accreditation cycle to begin organizing review schedules and activities.'}
            </span>
            {!search && filter === 'All' && (
              <button className="cycles-primary-button" onClick={() => setShowForm(true)}>
                <Plus size={15} /> Create your first cycle
              </button>
            )}
          </div>
        )}

        <div className="cycles-list-footer">
          <span>Showing {filteredCycles.length} of {cycles.length} cycles</span>
          <span>Local demonstration data · Not saved to the server</span>
        </div>
      </section>

      <div className="cycles-bottom-row">
        <button onClick={() => onNavigate('Programs')}><ArrowLeft size={14} /> Back to programs</button>
        <span><Clock3 size={13} /> Cycle records are temporary in this frontend phase</span>
      </div>
    </div>
  )
}
