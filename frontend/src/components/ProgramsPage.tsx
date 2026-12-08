import { useState } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  BookOpenCheck,
  Building2,
  Check,
  ChevronDown,
  Plus,
  Search,
  X,
} from 'lucide-react'

type ProgramStatus = 'Active' | 'For review' | 'Archived'

interface Program {
  id: number
  name: string
  degree: string
  college: string
  status: ProgramStatus
}

interface ProgramsPageProps {
  onNavigate: (view: 'Institutions' | 'Accreditation cycles') => void
}

export default function ProgramsPage({ onNavigate }: ProgramsPageProps) {
  const [programs, setPrograms] = useState<Program[]>([])
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')
  const [showForm, setShowForm] = useState(false)
  const [name, setName] = useState('')
  const [degree, setDegree] = useState('')
  const [college, setCollege] = useState('')
  const [status, setStatus] = useState<ProgramStatus>('Active')
  const [error, setError] = useState('')

  const filteredPrograms = programs.filter((program) => {
    const matchesSearch = `${program.name} ${program.degree} ${program.college}`
      .toLowerCase()
      .includes(search.toLowerCase())
    const matchesFilter = filter === 'All' || program.status === filter
    return matchesSearch && matchesFilter
  })

  const activeCount = programs.filter((p) => p.status === 'Active').length
  const reviewCount = programs.filter((p) => p.status === 'For review').length

  function addProgram(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!name.trim() || !degree.trim() || !college.trim()) {
      setError('Please complete all required fields.')
      return
    }

    setPrograms((current) => [
      ...current,
      {
        id: Date.now(),
        name: name.trim(),
        degree: degree.trim(),
        college: college.trim(),
        status,
      },
    ])
    setName('')
    setDegree('')
    setCollege('')
    setStatus('Active')
    setError('')
    setShowForm(false)
  }

  return (
    <div className="programs-page">
      <section className="programs-heading">
        <div>
          <div className="programs-eyebrow">
            <BookOpenCheck size={14} /> ACADEMIC PROGRAM MANAGEMENT
          </div>
          <h1>Programs</h1>
          <p>Organize and monitor academic programs across your institution.</p>
        </div>
        <button className="programs-primary-button" onClick={() => setShowForm(true)}>
          <Plus size={16} /> Add program
        </button>
      </section>

      <section className="programs-info-banner">
        <div className="programs-banner-icon"><BookOpenCheck size={20} /></div>
        <div>
          <strong>Manage your academic programs</strong>
          <span>Keep program information organized and prepare records for accreditation activities.</span>
        </div>
        <button onClick={() => onNavigate('Institutions')}>
          View institutions <ArrowRight size={14} />
        </button>
      </section>

      <section className="programs-stat-grid">
        <article className="programs-stat-card">
          <span>Total programs</span>
          <strong>{programs.length}</strong>
          <small>Programs in this session</small>
        </article>
        <article className="programs-stat-card">
          <span>Active programs</span>
          <strong>{activeCount}</strong>
          <small>Marked as active</small>
        </article>
        <article className="programs-stat-card">
          <span>For review</span>
          <strong>{reviewCount}</strong>
          <small>Require further attention</small>
        </article>
        <article className="programs-stat-card">
          <span>Archived</span>
          <strong>{programs.length - activeCount - reviewCount}</strong>
          <small>Archived program records</small>
        </article>
      </section>

      {showForm && (
        <section className="programs-form-panel">
          <div className="programs-form-heading">
            <div>
              <h2>Add academic program</h2>
              <p>Enter the program details below. This is a local frontend demonstration.</p>
            </div>
            <button className="programs-icon-button" onClick={() => setShowForm(false)} aria-label="Close form">
              <X size={18} />
            </button>
          </div>
          <form onSubmit={addProgram}>
            <label>
              Program name *
              <input value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Bachelor of Science in Information Technology" required />
            </label>
            <label>
              Degree / Program title *
              <input value={degree} onChange={(e) => setDegree(e.target.value)} placeholder="e.g. BS Information Technology" required />
            </label>
            <label>
              College / Department *
              <input value={college} onChange={(e) => setCollege(e.target.value)} placeholder="e.g. College of Information Systems" required />
            </label>
            <label>
              Status
              <select value={status} onChange={(e) => setStatus(e.target.value as ProgramStatus)}>
                <option>Active</option>
                <option>For review</option>
                <option>Archived</option>
              </select>
            </label>
            {error && <p className="programs-form-error" role="alert">{error}</p>}
            <div className="programs-form-actions">
              <button type="button" className="programs-secondary-button" onClick={() => setShowForm(false)}>Cancel</button>
              <button type="submit" className="programs-primary-button"><Check size={15} /> Add program</button>
            </div>
          </form>
        </section>
      )}

      <section className="programs-list-panel">
        <div className="programs-list-heading">
          <div>
            <h2>Academic programs</h2>
            <p>View and manage the programs listed in this workspace.</p>
          </div>
          <span className="programs-record-count">{filteredPrograms.length} records</span>
        </div>

        <div className="programs-toolbar">
          <div className="programs-search">
            <Search size={16} />
            <input
              aria-label="Search programs"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search programs..."
            />
            {search && <button onClick={() => setSearch('')} aria-label="Clear search"><X size={14} /></button>}
          </div>
          <label className="programs-filter">
            <span>Status:</span>
            <select value={filter} onChange={(e) => setFilter(e.target.value)}>
              <option>All</option>
              <option>Active</option>
              <option>For review</option>
              <option>Archived</option>
            </select>
            <ChevronDown size={13} />
          </label>
        </div>

        {filteredPrograms.length > 0 ? (
          <div className="programs-table-scroll">
            <table className="programs-table">
              <thead>
                <tr>
                  <th>PROGRAM</th>
                  <th>DEGREE / TITLE</th>
                  <th>COLLEGE / DEPARTMENT</th>
                  <th>STATUS</th>
                </tr>
              </thead>
              <tbody>
                {filteredPrograms.map((program) => (
                  <tr key={program.id}>
                    <td><strong>{program.name}</strong></td>
                    <td>{program.degree}</td>
                    <td>{program.college}</td>
                    <td><span className={`programs-status ${program.status.toLowerCase().replace(' ', '-')}`}>{program.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="programs-empty-state">
            <div className="programs-empty-icon"><BookOpenCheck size={24} /></div>
            <strong>{search || filter !== 'All' ? 'No matching programs found' : 'No academic programs yet'}</strong>
            <span>
              {search || filter !== 'All'
                ? 'Try changing your search term or status filter.'
                : 'Add an academic program to start organizing your accreditation workspace.'}
            </span>
            {!search && filter === 'All' && (
              <button className="programs-primary-button" onClick={() => setShowForm(true)}>
                <Plus size={15} /> Add your first program
              </button>
            )}
          </div>
        )}
        <div className="programs-list-footer">
          <span>Showing {filteredPrograms.length} of {programs.length} programs</span>
          <span>Local demonstration data · Not saved to the server</span>
        </div>
      </section>

      <div className="programs-bottom-link">
        <button onClick={() => onNavigate('Accreditation cycles')}>
          <ArrowLeft size={14} /> Go to accreditation cycles
        </button>
        <span><Building2 size={13} /> Institution association will be configured in a later phase</span>
      </div>
    </div>
  )
}
