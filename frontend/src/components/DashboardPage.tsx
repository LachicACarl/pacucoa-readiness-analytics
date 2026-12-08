import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  BookOpenCheck,
  Building2,
  CalendarDays,
  ClipboardCheck,
  FileText,
  Plus,
  ShieldCheck,
  Sparkles,
  Users,
} from 'lucide-react'

type DashboardView = 'Institutions' | 'Programs' | 'Accreditation cycles' | 'Reports' | 'Team & access'

interface DashboardPageProps {
  onNavigate: (view: DashboardView) => void
}

const metrics = [
  { label: 'Institutions', value: '—', note: 'Registered institutions', icon: Building2, tone: 'blue' },
  { label: 'Programs', value: '—', note: 'Programs being monitored', icon: BookOpenCheck, tone: 'violet' },
  { label: 'Accreditation cycles', value: '—', note: 'Active review cycles', icon: ClipboardCheck, tone: 'amber' },
  { label: 'Overall readiness', value: '—', note: 'Awaiting assessment data', icon: Activity, tone: 'green' },
]

export default function DashboardPage({ onNavigate }: DashboardPageProps) {
  return (
    <div className="dashboard-page">
      <section className="dashboard-heading">
        <div>
          <div className="dashboard-eyebrow">
            <span className="dashboard-live-dot" />
            PACUCOA READINESS ANALYTICS
            <span className="dashboard-eyebrow-divider">/</span>
            WORKSPACE OVERVIEW
          </div>
          <h1>Welcome to your workspace</h1>
          <p>Monitor institutional information and accreditation readiness in one place.</p>
        </div>
        <button className="dashboard-primary-action" onClick={() => onNavigate('Institutions')}>
          <Plus size={16} /> Add institution
        </button>
      </section>

      <section className="dashboard-welcome-banner">
        <div className="dashboard-banner-icon"><Sparkles size={20} /></div>
        <div className="dashboard-banner-copy">
          <strong>Your readiness workspace is ready</strong>
          <span>Start by organizing your institution and academic programs. Assessment insights will appear as data becomes available.</span>
        </div>
        <button onClick={() => onNavigate('Institutions')}>
          Set up workspace <ArrowUpRight size={15} />
        </button>
      </section>

      <section className="dashboard-metrics" aria-label="Workspace summary">
        {metrics.map(({ label, value, note, icon: Icon, tone }) => (
          <article className="dashboard-metric-card" key={label}>
            <div className="dashboard-metric-top">
              <span>{label}</span>
              <div className={`dashboard-metric-icon ${tone}`}><Icon size={18} /></div>
            </div>
            <strong className="dashboard-metric-value">{value}</strong>
            <span className="dashboard-metric-note">{note}</span>
          </article>
        ))}
      </section>

      <section className="dashboard-main-grid">
        <article className="dashboard-panel dashboard-readiness-panel">
          <div className="dashboard-panel-heading">
            <div>
              <h2>Readiness overview</h2>
              <p>Assessment progress across accreditation areas</p>
            </div>
            <span className="dashboard-status-pill">Awaiting data</span>
          </div>
          <div className="dashboard-readiness-empty">
            <div className="dashboard-readiness-visual">
              <div className="dashboard-readiness-ring">
                <ShieldCheck size={28} />
              </div>
            </div>
            <strong>No assessment data available yet</strong>
            <span>Readiness indicators will appear here once assessment information is recorded.</span>
            <button onClick={() => onNavigate('Programs')}>
              Explore programs <ArrowRight size={14} />
            </button>
          </div>
        </article>

        <article className="dashboard-panel dashboard-activity-panel">
          <div className="dashboard-panel-heading">
            <div>
              <h2>Recent activity</h2>
              <p>Latest workspace updates</p>
            </div>
            <span className="dashboard-panel-icon"><Activity size={17} /></span>
          </div>
          <div className="dashboard-activity-empty">
            <div className="dashboard-activity-icon"><FileText size={21} /></div>
            <strong>No recent activity</strong>
            <span>Updates and milestones will be displayed here when available.</span>
          </div>
          <div className="dashboard-panel-foot">
            <span className="dashboard-foot-dot" />
            Activity feed is not connected in this frontend phase
          </div>
        </article>
      </section>

      <section className="dashboard-lower-grid">
        <article className="dashboard-panel dashboard-shortcuts-panel">
          <div className="dashboard-panel-heading">
            <div>
              <h2>Workspace shortcuts</h2>
              <p>Quick access to common areas</p>
            </div>
          </div>
          <div className="dashboard-shortcuts">
            <button onClick={() => onNavigate('Institutions')}>
              <span className="dashboard-shortcut-icon blue"><Building2 size={18} /></span>
              <span><strong>Institutions</strong><small>Manage institution records</small></span>
              <ArrowUpRight size={15} />
            </button>
            <button onClick={() => onNavigate('Programs')}>
              <span className="dashboard-shortcut-icon violet"><BookOpenCheck size={18} /></span>
              <span><strong>Programs</strong><small>Review academic programs</small></span>
              <ArrowUpRight size={15} />
            </button>
            <button onClick={() => onNavigate('Accreditation cycles')}>
              <span className="dashboard-shortcut-icon amber"><ClipboardCheck size={18} /></span>
              <span><strong>Accreditation cycles</strong><small>View accreditation activities</small></span>
              <ArrowUpRight size={15} />
            </button>
            <button onClick={() => onNavigate('Reports')}>
              <span className="dashboard-shortcut-icon green"><FileText size={18} /></span>
              <span><strong>Reports & analytics</strong><small>View reporting workspace</small></span>
              <ArrowUpRight size={15} />
            </button>
            <button onClick={() => onNavigate('Team & access')}>
              <span className="dashboard-shortcut-icon slate"><Users size={18} /></span>
              <span><strong>Team & access</strong><small>Manage workspace access</small></span>
              <ArrowUpRight size={15} />
            </button>
          </div>
        </article>

        <article className="dashboard-panel dashboard-cycle-panel">
          <div className="dashboard-panel-heading">
            <div>
              <h2>Accreditation cycles</h2>
              <p>Upcoming and ongoing accreditation reviews</p>
            </div>
            <CalendarDays size={18} className="dashboard-calendar-icon" />
          </div>
          <div className="dashboard-cycle-empty">
            <div className="dashboard-cycle-icon"><ClipboardCheck size={22} /></div>
            <strong>No accreditation cycles yet</strong>
            <span>Created cycles will be organized and displayed in this section.</span>
            <button onClick={() => onNavigate('Accreditation cycles')}>
              View accreditation cycles <ArrowRight size={14} />
            </button>
          </div>
        </article>
      </section>

      <footer className="dashboard-footer">
        <span>© 2026 PACUCOA Readiness Analytics</span>
        <span><ShieldCheck size={13} /> Frontend development prototype · No live readiness data</span>
      </footer>
    </div>
  )
}
