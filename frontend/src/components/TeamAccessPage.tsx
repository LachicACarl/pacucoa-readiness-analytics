import { useMemo, useState } from 'react'
import {
  Check,
  Mail,
  Plus,
  Search,
  ShieldCheck,
  UserRound,
  Users,
  X,
  LockKeyhole,
} from 'lucide-react'

type TeamRole = 'Administrator' | 'Institution Administrator' | 'Staff'
type MemberStatus = 'Active' | 'Pending' | 'Inactive'

interface TeamMember {
  id: number
  name: string
  email: string
  role: TeamRole
  status: MemberStatus
}

const roleDescriptions = [
  {
    name: 'Administrator',
    description: 'Workspace-wide administration and access oversight.',
    access: ['Manage workspace settings', 'Manage team access', 'Manage institutions', 'Review reports'],
  },
  {
    name: 'Institution Administrator',
    description: 'Manage assigned institution information and academic records.',
    access: ['View institution details', 'Manage institution settings', 'Manage colleges', 'Manage programs'],
  },
  {
    name: 'Staff',
    description: 'Access assigned workspace information and operational tasks.',
    access: ['View assigned records', 'Review program information', 'View accreditation schedules'],
  },
]

export default function TeamAccessPage() {
  const [members, setMembers] = useState<TeamMember[]>([])
  const [search, setSearch] = useState('')
  const [roleFilter, setRoleFilter] = useState('All roles')
  const [statusFilter, setStatusFilter] = useState('All statuses')
  const [showForm, setShowForm] = useState(false)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [role, setRole] = useState<TeamRole>('Staff')
  const [status, setStatus] = useState<MemberStatus>('Pending')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const filteredMembers = useMemo(() => members.filter((member) => {
    const matchesSearch = `${member.name} ${member.email}`.toLowerCase().includes(search.toLowerCase())
    const matchesRole = roleFilter === 'All roles' || member.role === roleFilter
    const matchesStatus = statusFilter === 'All statuses' || member.status === statusFilter
    return matchesSearch && matchesRole && matchesStatus
  }), [members, search, roleFilter, statusFilter])

  const activeCount = members.filter((member) => member.status === 'Active').length
  const pendingCount = members.filter((member) => member.status === 'Pending').length
  const inactiveCount = members.filter((member) => member.status === 'Inactive').length

  function addMember(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setNotice('')

    if (!name.trim() || !email.trim()) {
      setError('Please provide the member name and email address.')
      return
    }

    const normalizedEmail = email.trim().toLowerCase()
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalizedEmail)) {
      setError('Please enter a valid email address.')
      return
    }

    if (members.some((member) => member.email.toLowerCase() === normalizedEmail)) {
      setError('This email address is already listed.')
      return
    }

    setMembers((current) => [
      ...current,
      {
        id: Date.now(),
        name: name.trim(),
        email: normalizedEmail,
        role,
        status,
      },
    ])

    setName('')
    setEmail('')
    setRole('Staff')
    setStatus('Pending')
    setShowForm(false)
    setNotice('Member added to the local demonstration directory. No invitation was sent.')
  }

  function updateMemberStatus(id: number, nextStatus: MemberStatus) {
    setMembers((current) =>
      current.map((member) => member.id === id ? { ...member, status: nextStatus } : member),
    )
  }

  return (
    <div className="team-page">
      <section className="team-heading">
        <div>
          <div className="team-eyebrow"><Users size={14} /> WORKSPACE ADMINISTRATION</div>
          <h1>Team &amp; Access</h1>
          <p>Manage workspace members, review roles, and understand access levels.</p>
        </div>
        <button className="team-primary-button" onClick={() => { setShowForm(true); setNotice('') }}>
          <Plus size={16} /> Add member
        </button>
      </section>

      <section className="team-banner">
        <div className="team-banner-icon"><ShieldCheck size={21} /></div>
        <div>
          <strong>Workspace access overview</strong>
          <span>Review team membership and the responsibilities associated with each role.</span>
        </div>
        <span className="team-demo-badge">Frontend preview</span>
      </section>

      <section className="team-stats">
        <article className="team-stat-card">
          <div><span>Total members</span><Users size={18} /></div>
          <strong>{members.length}</strong>
          <small>Listed in this session</small>
        </article>
        <article className="team-stat-card">
          <div><span>Active members</span><Check size={18} /></div>
          <strong>{activeCount}</strong>
          <small>Marked as active</small>
        </article>
        <article className="team-stat-card">
          <div><span>Pending members</span><Mail size={18} /></div>
          <strong>{pendingCount}</strong>
          <small>Awaiting access confirmation</small>
        </article>
        <article className="team-stat-card">
          <div><span>Inactive members</span><LockKeyhole size={18} /></div>
          <strong>{inactiveCount}</strong>
          <small>Marked as inactive</small>
        </article>
      </section>

      {notice && (
        <div className="team-notice" role="status">
          <Check size={16} /> {notice}
          <button onClick={() => setNotice('')} aria-label="Dismiss notice"><X size={15} /></button>
        </div>
      )}

      {showForm && (
        <section className="team-form-panel">
          <div className="team-panel-heading">
            <div>
              <h2>Add team member</h2>
              <p>Add a sample member to the local directory. This does not send an invitation.</p>
            </div>
            <button className="team-icon-button" onClick={() => setShowForm(false)} aria-label="Close form">
              <X size={18} />
            </button>
          </div>
          <form onSubmit={addMember}>
            <label>
              Full name *
              <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Enter full name" required />
            </label>
            <label>
              Email address *
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="name@example.com" required />
            </label>
            <label>
              Assigned role
              <select value={role} onChange={(e) => setRole(e.target.value as TeamRole)}>
                <option>Administrator</option>
                <option>Institution Administrator</option>
                <option>Staff</option>
              </select>
            </label>
            <label>
              Member status
              <select value={status} onChange={(e) => setStatus(e.target.value as MemberStatus)}>
                <option>Pending</option>
                <option>Active</option>
                <option>Inactive</option>
              </select>
            </label>
            {error && <p className="team-form-error" role="alert">{error}</p>}
            <div className="team-form-actions">
              <button type="button" className="team-secondary-button" onClick={() => setShowForm(false)}>Cancel</button>
              <button type="submit" className="team-primary-button"><Plus size={15} /> Add to directory</button>
            </div>
          </form>
        </section>
      )}

      <section className="team-directory">
        <div className="team-panel-heading">
          <div>
            <h2>Team directory</h2>
            <p>View the members currently listed in this workspace.</p>
          </div>
          <span className="team-record-count">{filteredMembers.length} records</span>
        </div>

        <div className="team-toolbar">
          <div className="team-search">
            <Search size={16} />
            <input
              aria-label="Search team members"
              placeholder="Search by name or email..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            {search && <button onClick={() => setSearch('')} aria-label="Clear search"><X size={14} /></button>}
          </div>
          <label>
            <span>Role</span>
            <select value={roleFilter} onChange={(e) => setRoleFilter(e.target.value)}>
              <option>All roles</option>
              <option>Administrator</option>
              <option>Institution Administrator</option>
              <option>Staff</option>
            </select>
          </label>
          <label>
            <span>Status</span>
            <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
              <option>All statuses</option>
              <option>Active</option>
              <option>Pending</option>
              <option>Inactive</option>
            </select>
          </label>
        </div>

        {filteredMembers.length > 0 ? (
          <div className="team-table-wrap">
            <table className="team-table">
              <thead>
                <tr>
                  <th>MEMBER</th>
                  <th>ROLE</th>
                  <th>STATUS</th>
                  <th>UPDATE STATUS</th>
                </tr>
              </thead>
              <tbody>
                {filteredMembers.map((member) => (
                  <tr key={member.id}>
                    <td>
                      <div className="team-member-cell">
                        <div className="team-avatar"><UserRound size={17} /></div>
                        <div><strong>{member.name}</strong><small>{member.email}</small></div>
                      </div>
                    </td>
                    <td><span className="team-role-label">{member.role}</span></td>
                    <td><span className={`team-status ${member.status.toLowerCase()}`}>{member.status}</span></td>
                    <td>
                      <select
                        className="team-row-select"
                        aria-label={`Update status for ${member.name}`}
                        value={member.status}
                        onChange={(e) => updateMemberStatus(member.id, e.target.value as MemberStatus)}
                      >
                        <option>Active</option>
                        <option>Pending</option>
                        <option>Inactive</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="team-empty-state">
            <div className="team-empty-icon"><Users size={25} /></div>
            <strong>{search || roleFilter !== 'All roles' || statusFilter !== 'All statuses' ? 'No matching members found' : 'No team members yet'}</strong>
            <span>
              {search || roleFilter !== 'All roles' || statusFilter !== 'All statuses'
                ? 'Try changing your search or filters.'
                : 'Add a member to preview how the workspace directory will look.'}
            </span>
            {!search && roleFilter === 'All roles' && statusFilter === 'All statuses' && (
              <button className="team-primary-button" onClick={() => setShowForm(true)}>
                <Plus size={15} /> Add first member
              </button>
            )}
          </div>
        )}
        <div className="team-list-footer">
          <span>Showing {filteredMembers.length} of {members.length} members</span>
          <span>Temporary browser data · No real invitations</span>
        </div>
      </section>

      <section className="team-roles-section">
        <div className="team-roles-heading">
          <div>
            <h2>Roles &amp; access levels</h2>
            <p>Reference overview of the workspace roles.</p>
          </div>
          <span><LockKeyhole size={13} /> Reference only</span>
        </div>
        <div className="team-role-grid">
          {roleDescriptions.map((item, index) => (
            <article className="team-role-card" key={item.name}>
              <div className={`team-role-icon role-${index}`}><ShieldCheck size={19} /></div>
              <h3>{item.name}</h3>
              <p>{item.description}</p>
              <div className="team-permission-heading">ACCESS OVERVIEW</div>
              <ul>
                {item.access.map((access) => <li key={access}><Check size={13} /> {access}</li>)}
              </ul>
            </article>
          ))}
        </div>
        <p className="team-permission-note">
          This is a UI reference, not an editable or enforced permission configuration. Actual access is controlled separately.
        </p>
      </section>
    </div>
  )
}
