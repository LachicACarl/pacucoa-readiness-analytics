import { useCallback, useEffect, useState } from 'react'
import {
  ArrowLeft, Building2, ChevronRight, CirclePlus, Edit3,
  Globe2, LoaderCircle, RefreshCw, Search, X
} from 'lucide-react'
import { apiRequest, ApiError } from '../services/api'

interface Institution {
  id: string
  name: string
  code: string
  country: string
  created_at: string
  updated_at: string
}

interface InstitutionPayload {
  name: string
  code: string
  country: string
}

type PageMode = 'list' | 'create' | 'details' | 'edit'

const emptyForm: InstitutionPayload = {
  name: '',
  code: '',
  country: 'PH',
}

function formatDate(value: string): string {
  const date = new Date(value)
  return Number.isNaN(date.getTime())
    ? '—'
    : date.toLocaleDateString(undefined, {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      })
}

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message
  return 'Something went wrong. Please try again.'
}

export default function InstitutionsPage() {
  const [institutions, setInstitutions] = useState<Institution[]>([])
  const [selected, setSelected] = useState<Institution | null>(null)
  const [mode, setMode] = useState<PageMode>('list')
  const [form, setForm] = useState<InstitutionPayload>(emptyForm)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const loadInstitutions = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const result = await apiRequest<Institution[]>('/api/v1/institutions')
      setInstitutions(result)
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadInstitutions()
  }, [loadInstitutions])

  const filtered = institutions.filter((institution) => {
    const query = search.trim().toLowerCase()
    return (
      institution.name.toLowerCase().includes(query) ||
      institution.code.toLowerCase().includes(query) ||
      institution.country.toLowerCase().includes(query)
    )
  })

  function openCreate() {
    setForm(emptyForm)
    setSelected(null)
    setError('')
    setNotice('')
    setMode('create')
  }

  function openDetails(institution: Institution) {
    setSelected(institution)
    setError('')
    setNotice('')
    setMode('details')
  }

  function openEdit() {
    if (!selected) return
    setForm({
      name: selected.name,
      code: selected.code,
      country: selected.country,
    })
    setError('')
    setNotice('')
    setMode('edit')
  }

  async function saveInstitution(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSaving(true)
    setError('')
    setNotice('')

    const payload = {
      name: form.name.trim(),
      code: form.code.trim().toUpperCase(),
      country: form.country.trim().toUpperCase(),
    }

    try {
      if (mode === 'create') {
        const created = await apiRequest<Institution>(
          '/api/v1/institutions',
          {
            method: 'POST',
            body: JSON.stringify(payload),
          },
        )
        setInstitutions((current) => [created, ...current])
        setSelected(created)
        setNotice('Institution created successfully.')
        setMode('details')
      } else if (mode === 'edit' && selected) {
        const updated = await apiRequest<Institution>(
          `/api/v1/institutions/${selected.id}`,
          {
            method: 'PATCH',
            body: JSON.stringify(payload),
          },
        )
        setInstitutions((current) =>
          current.map((item) => item.id === updated.id ? updated : item),
        )
        setSelected(updated)
        setNotice('Institution updated successfully.')
        setMode('details')
      }
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const heading =
    mode === 'create' ? 'Add institution'
    : mode === 'edit' ? 'Edit institution'
    : mode === 'details' ? 'Institution details'
    : 'Institutions'

  return (
    <section className="institutions-page">
      <div className="institution-page-heading">
        <div>
          <div className="institution-eyebrow">
            <Building2 size={13} /> INSTITUTION MANAGEMENT
          </div>
          <h1>{heading}</h1>
          <p>
            {mode === 'list'
              ? 'Manage institutions registered in your readiness workspace.'
              : mode === 'create'
              ? 'Register a new institution in the platform.'
              : mode === 'edit'
              ? 'Update the institution information.'
              : 'Review the institution information.'}
          </p>
        </div>

        {mode === 'list' && (
          <button className="primary-button" onClick={openCreate}>
            <CirclePlus size={16} /> Add institution
          </button>
        )}

        {mode === 'details' && selected && (
          <button className="secondary-button" onClick={openEdit}>
            <Edit3 size={15} /> Edit institution
          </button>
        )}
      </div>

      {notice && <div className="institution-success" role="status">{notice}</div>}
      {error && <div className="institution-error" role="alert">{error}</div>}

      {mode === 'list' && (
        <>
          <div className="institution-summary">
            <div className="institution-summary-icon"><Building2 size={20} /></div>
            <div>
              <span>Total accessible institutions</span>
              <strong>{institutions.length}</strong>
            </div>
            <span className="institution-summary-note">
              Based on your account permissions
            </span>
          </div>

          <div className="institution-table-panel">
            <div className="institution-table-toolbar">
              <div>
                <h2>Registered institutions</h2>
                <p>Institutions you are authorized to access</p>
              </div>
              <div className="institution-toolbar-actions">
                <label className="institution-search">
                  <Search size={15} />
                  <input
                    value={search}
                    onChange={(event) => setSearch(event.target.value)}
                    placeholder="Search institutions..."
                  />
                  {search && (
                    <button
                      aria-label="Clear search"
                      onClick={() => setSearch('')}
                    >
                      <X size={14} />
                    </button>
                  )}
                </label>
                <button
                  className="institution-refresh"
                  onClick={() => void loadInstitutions()}
                  disabled={loading}
                  aria-label="Refresh institutions"
                >
                  <RefreshCw size={16} />
                </button>
              </div>
            </div>

            {loading ? (
              <div className="institution-state">
                <LoaderCircle className="spin" size={24} />
                <strong>Loading institutions</strong>
                <span>Retrieving authorized institution records...</span>
              </div>
            ) : error ? (
              <div className="institution-state">
                <Building2 size={26} />
                <strong>Unable to load institutions</strong>
                <span>{error}</span>
                <button className="secondary-button" onClick={() => void loadInstitutions()}>
                  Try again
                </button>
              </div>
            ) : filtered.length === 0 ? (
              <div className="institution-state">
                <Building2 size={27} />
                <strong>{search ? 'No matching institutions' : 'No institutions yet'}</strong>
                <span>
                  {search
                    ? 'Try another name, code, or country.'
                    : 'Add an institution to begin organizing accreditation readiness.'}
                </span>
                {!search && (
                  <button className="primary-button" onClick={openCreate}>
                    <CirclePlus size={15} /> Add institution
                  </button>
                )}
              </div>
            ) : (
              <div className="institution-table-scroll">
                <table className="institution-table">
                  <thead>
                    <tr>
                      <th>INSTITUTION</th>
                      <th>CODE</th>
                      <th>COUNTRY</th>
                      <th>DATE CREATED</th>
                      <th></th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map((institution) => (
                      <tr key={institution.id}>
                        <td>
                          <div className="institution-name-cell">
                            <span className="institution-row-icon"><Building2 size={17} /></span>
                            <strong>{institution.name}</strong>
                          </div>
                        </td>
                        <td><span className="institution-code">{institution.code}</span></td>
                        <td><span className="institution-country"><Globe2 size={13} /> {institution.country}</span></td>
                        <td>{formatDate(institution.created_at)}</td>
                        <td>
                          <button
                            className="institution-open"
                            onClick={() => openDetails(institution)}
                            aria-label={`View ${institution.name}`}
                          >
                            <ChevronRight size={17} />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            <div className="institution-table-footer">
              Showing {filtered.length} of {institutions.length} institutions
            </div>
          </div>
        </>
      )}

      {(mode === 'create' || mode === 'edit') && (
        <div className="institution-form-panel">
          <button className="institution-back" onClick={() => setMode(mode === 'edit' ? 'details' : 'list')}>
            <ArrowLeft size={15} /> Back
          </button>
          <div className="institution-form-heading">
            <h2>Institution information</h2>
            <p>Enter the official institution details below.</p>
          </div>
          <form onSubmit={saveInstitution}>
            <label>
              Institution name <span>*</span>
              <input
                required
                maxLength={200}
                value={form.name}
                onChange={(event) => setForm({ ...form, name: event.target.value })}
                placeholder="e.g. Pamantasan ng Lungsod ng Maynila"
              />
            </label>
            <label>
              Institution code <span>*</span>
              <input
                required
                maxLength={40}
                value={form.code}
                onChange={(event) => setForm({ ...form, code: event.target.value.toUpperCase() })}
                placeholder="e.g. PLM"
              />
              <small>Use a unique institutional identifier.</small>
            </label>
            <label>
              Country code <span>*</span>
              <input
                required
                minLength={2}
                maxLength={2}
                value={form.country}
                onChange={(event) => setForm({ ...form, country: event.target.value.toUpperCase() })}
                placeholder="PH"
              />
              <small>Use the two-letter country code, such as PH.</small>
            </label>
            <div className="institution-form-actions">
              <button
                type="button"
                className="secondary-button"
                onClick={() => setMode(mode === 'edit' ? 'details' : 'list')}
                disabled={saving}
              >
                Cancel
              </button>
              <button type="submit" className="primary-button" disabled={saving}>
                {saving && <LoaderCircle className="spin" size={15} />}
                {saving ? 'Saving...' : mode === 'create' ? 'Create institution' : 'Save changes'}
              </button>
            </div>
          </form>
        </div>
      )}

      {mode === 'details' && selected && (
        <div className="institution-details-panel">
          <button className="institution-back" onClick={() => { setMode('list'); setNotice('') }}>
            <ArrowLeft size={15} /> Back to institutions
          </button>
          <div className="institution-details-title">
            <div className="institution-details-icon"><Building2 size={25} /></div>
            <div>
              <h2>{selected.name}</h2>
              <span className="institution-code">{selected.code}</span>
            </div>
          </div>
          <div className="institution-detail-grid">
            <div><span>Institution name</span><strong>{selected.name}</strong></div>
            <div><span>Institution code</span><strong>{selected.code}</strong></div>
            <div><span>Country</span><strong>{selected.country}</strong></div>
            <div><span>Date created</span><strong>{formatDate(selected.created_at)}</strong></div>
            <div><span>Last updated</span><strong>{formatDate(selected.updated_at)}</strong></div>
            <div><span>Institution ID</span><strong className="institution-id">{selected.id}</strong></div>
          </div>
          <div className="institution-detail-note">
            User assignments, colleges, programs, and accreditation cycles will be managed in their respective modules.
          </div>
        </div>
      )}
    </section>
  )
}
