import { useState } from 'react'
import InstitutionsPage from './components/InstitutionsPage'
import DashboardPage from './components/DashboardPage'
import ProgramsPage from './components/ProgramsPage'
import AccreditationCyclesPage from './components/AccreditationCyclesPage'
import ReportsPage from './components/ReportsPage'
import TeamAccessPage from './components/TeamAccessPage'
import { Activity, ArrowDownRight, ArrowUpRight, Bell, BookOpenCheck, Building2, ChevronDown, CircleHelp, ClipboardCheck, FileText, LayoutDashboard, LockKeyhole, LogOut, Menu, Search, Settings, ShieldCheck, Sparkles, Users, X } from 'lucide-react'

type View = 'Dashboard' | 'Institutions' | 'Programs' | 'Accreditation cycles' | 'Reports' | 'Team & access'
const nav = [
  { label: 'Dashboard' as View, icon: LayoutDashboard }, { label: 'Institutions' as View, icon: Building2 },
  { label: 'Programs' as View, icon: BookOpenCheck }, { label: 'Accreditation cycles' as View, icon: ClipboardCheck },
]
const metrics = [
  { label: 'Institutions', value: 'â€”', note: 'Add your first institution', icon: Building2, tint: 'blue' },
  { label: 'Programs tracked', value: 'â€”', note: 'Across all institutions', icon: BookOpenCheck, tint: 'violet' },
  { label: 'Active accreditation cycles', value: 'â€”', note: 'Currently in progress', icon: ClipboardCheck, tint: 'amber' },
  { label: 'Readiness score', value: 'â€”', note: 'Awaiting historical data', icon: Activity, tint: 'green' },
]

function Login({ onClose }: { onClose: () => void }) {
  const [message, setMessage] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [remember, setRemember] = useState(true)

  return (
    <div className="overlay login-overlay" role="presentation" onMouseDown={(event) => {
      if (event.target === event.currentTarget) onClose()
    }}>
      <section className="login-card login-card-redesigned" role="dialog" aria-modal="true" aria-labelledby="login-title">
        <button className="icon-button close" onClick={onClose} aria-label="Close sign in">
          <X size={19} />
        </button>

        <aside className="login-aside">
          <div className="login-brand">
            <div className="brand-mark login-mark"><ShieldCheck size={25} /></div>
            <div><strong>PACUCOA</strong><span>READINESS ANALYTICS</span></div>
          </div>

          <div className="login-aside-content">
            <span className="login-kicker">INSTITUTIONAL WORKSPACE</span>
            <h2>Advancing quality through readiness.</h2>
            <p>A centralized workspace for organizing institutional information and preparing for accreditation.</p>

            <div className="login-feature">
              <span><ShieldCheck size={17} /></span>
              <div><strong>Institution-focused access</strong><small>Designed for authorized institutional users.</small></div>
            </div>
            <div className="login-feature">
              <span><LockKeyhole size={17} /></span>
              <div><strong>Secure access experience</strong><small>Authentication integration will be added in a later phase.</small></div>
            </div>
          </div>

          <div className="login-aside-footer">
            <span className="login-footer-dot" />
            FRONTEND PREVIEW · DEVELOPMENT ENVIRONMENT
          </div>
        </aside>

        <div className="login-form-side">
          <div className="login-form-content">
            <span className="login-welcome">WELCOME BACK</span>
            <h1 id="login-title">Sign in to your workspace</h1>
            <p className="login-description">Enter your institutional account details to continue.</p>

            <form onSubmit={(event) => {
              event.preventDefault()
              setMessage('Sign-in is a visual preview. Authentication is not connected yet.')
            }}>
              <label className="login-field">
                <span>Email address</span>
                <input
                  type="email"
                  autoComplete="email"
                  placeholder="you@institution.edu.ph"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  required
                />
              </label>

              <label className="login-field">
                <span>Password</span>
                <input
                  type="password"
                  autoComplete="current-password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  minLength={12}
                  required
                />
              </label>

              <div className="login-options">
                <label className="login-remember">
                  <input type="checkbox" checked={remember} onChange={(event) => setRemember(event.target.checked)} />
                  <span>Remember me</span>
                </label>
                <button type="button" className="login-forgot" onClick={() => setMessage('For account assistance, contact your institution administrator.')}>
                  Forgot password?
                </button>
              </div>

              {message && <p className="login-message" role="status">{message}</p>}

              <button className="primary-button full login-submit" type="submit">
                <LockKeyhole size={16} /> Sign in to workspace
              </button>
            </form>

            <div className="login-divider"><span>INSTITUTIONAL ACCESS</span></div>
            <p className="login-access-note">Access is managed by your institution administrator. If you need an account, please contact your designated administrator.</p>
          </div>

          <div className="login-bottom">
            <span>© 2026 PACUCOA Readiness Analytics</span>
            <span><ShieldCheck size={13} /> Local development prototype</span>
          </div>
        </div>
      </section>
    </div>
  )
}

export default function App() {
  const [view, setView] = useState<View>('Dashboard')
  const [showLogin, setShowLogin] = useState(false)
  const [mobileNav, setMobileNav] = useState(false)
  return <div className="app-shell">
    <aside className={`sidebar ${mobileNav ? 'sidebar-open' : ''}`}><div className="brand"><div className="brand-mark"><ShieldCheck size={22} /></div><div><strong>PACUCOA</strong><span>READINESS ANALYTICS</span></div><button className="icon-button mobile-close" onClick={() => setMobileNav(false)} aria-label="Close navigation"><X size={19} /></button></div>
      <div className="workspace"><div className="workspace-avatar">DI</div><div className="workspace-copy"><strong>Demo Institution</strong><span>Institution workspace</span></div><ChevronDown size={15} /></div>
      <p className="nav-caption">WORKSPACE</p><nav>{nav.map(({ label, icon: Icon }) => <button key={label} onClick={() => { setView(label); setMobileNav(false) }} className={`nav-item ${view === label ? 'active' : ''}`}><Icon size={18} /><span>{label}</span>{label === 'Accreditation cycles' && <span className="nav-count">0</span>}</button>)}</nav>
      <p className="nav-caption management-caption">MANAGEMENT</p><nav>{[{ label: 'Reports' as View, icon: FileText }, { label: 'Team & access' as View, icon: Users }].map(({ label, icon: Icon }) => <button key={label} onClick={() => { setView(label); setMobileNav(false) }} className={`nav-item ${view === label ? 'active' : ''}`}><Icon size={18} /><span>{label}</span></button>)}</nav>
      <div className="sidebar-bottom"><div className="help-card"><div className="help-icon"><CircleHelp size={17} /></div><strong>Need a hand?</strong><span>Explore the readiness guide<br />and get started.</span><button onClick={() => setView('Reports')}>Open guide <ArrowUpRight size={14} /></button></div><button className="nav-item bottom-link"><Settings size={18} /><span>Settings</span></button><div className="profile"><div className="profile-avatar">DA</div><div className="profile-copy"><strong>Demo Administrator</strong><span>Administrator</span></div><button className="icon-button" aria-label="Sign out"><LogOut size={17} /></button></div></div>
    </aside>
    {mobileNav && <button className="scrim" aria-label="Close menu" onClick={() => setMobileNav(false)} />}
    <main className="main-area"><header className="topbar"><div className="breadcrumbs"><button className="icon-button mobile-menu" onClick={() => setMobileNav(true)} aria-label="Open menu"><Menu size={20} /></button><span>Workspace</span><span className="crumb-divider">/</span><strong>{view}</strong></div><div className="top-actions"><button className="search-button"><Search size={16} /><span>Search anything...</span><kbd>âŒ˜ K</kbd></button><button className="icon-button notification" aria-label="Notifications"><Bell size={19} /><i /></button><div className="top-divider" /><button className="institution-chip"><span>DI</span> Demo Institution <ChevronDown size={14} /></button><button className="primary-button top-login" onClick={() => setShowLogin(true)}>Sign in</button></div></header>
      <div className="content">{view === 'Institutions' ? <InstitutionsPage /> : view === 'Dashboard' ? <DashboardPage onNavigate={setView} /> : view === 'Programs' ? <ProgramsPage onNavigate={setView} /> : view === 'Accreditation cycles' ? <AccreditationCyclesPage onNavigate={setView} /> : view === 'Reports' ? <ReportsPage onNavigate={setView} /> : view === 'Team & access' ? <TeamAccessPage /> : <><div className="welcome-row"><div><div className="date-label"><span className="live-dot" /> YOUR READINESS OVERVIEW <span className="date-divider">Â·</span> DECEMBER 2026</div><h1>{view}</h1><p className="subtitle">{`Explore your institution workspace and readiness information.`}</p></div><button className="secondary-button" onClick={() => setView('Accreditation cycles')}><ClipboardCheck size={16} /> View accreditation cycles <ArrowUpRight size={15} /></button></div>
        <div className="notice"><div className="notice-icon"><Sparkles size={19} /></div><div className="notice-copy"><strong>Your readiness workspace is ready</strong><span>Start by adding your institution and programs. Historical data can be imported when available.</span></div><button className="notice-action" onClick={() => setView('Institutions')}>Set up workspace <ArrowUpRight size={15} /></button><button className="icon-button notice-dismiss" aria-label="Dismiss"><X size={17} /></button></div>
        <section className="metric-grid" aria-label="Readiness overview metrics">{metrics.map(({ label, value, note, icon: Icon, tint }, i) => <article className="metric-card" key={label}><div className="metric-top"><span>{label}</span><span className={`metric-icon ${tint}`}><Icon size={17} /></span></div><div className="metric-value">{value}</div><div className="metric-note">{i === 3 ? <span className="pending-dot" /> : null}{note}</div><div className="metric-spark" aria-hidden="true">{[27, 37, 31, 49, 43, 62, 52, 72, 60, 82, 69, 91].map((h, j) => <i key={j} style={{ height: `${h}%` }} />)}</div></article>)}</section>
        <div className="section-grid"><section className="panel progress-panel"><div className="panel-heading"><div><h2>Readiness by accreditation area</h2><p>Track evidence coverage across key areas</p></div><button className="quiet-button">This cycle <ChevronDown size={14} /></button></div><div className="empty-chart"><div className="chart-illustration"><div className="chart-ring"><span><Activity size={21} /></span></div><i className="chart-point point-a"/><i className="chart-point point-b"/><i className="chart-point point-c"/></div><strong>No readiness data yet</strong><span>Add program evidence to see progress across accreditation areas.</span><button className="text-button" onClick={() => setView('Programs')}>Explore programs <ArrowUpRight size={14} /></button></div></section>
          <section className="panel activity-panel"><div className="panel-heading"><div><h2>Recent activity</h2><p>Latest updates in your workspace</p></div><button className="quiet-button">View all <ArrowUpRight size={14} /></button></div><div className="activity-empty"><div className="activity-empty-icon"><FileText size={20} /></div><strong>Itâ€™s quiet for now</strong><span>Workspace updates and milestones will show up here.</span></div><div className="activity-foot"><span className="activity-led"/> Activity feed will be enabled when backend workflows are implemented</div></section></div>
        <div className="bottom-grid"><section className="panel cycle-panel"><div className="panel-heading"><div><h2>Accreditation cycles</h2><p>Your upcoming and active reviews</p></div><button className="quiet-button" onClick={() => setView('Accreditation cycles')}>All cycles <ArrowUpRight size={14} /></button></div><div className="empty-row"><div className="empty-row-icon"><ClipboardCheck size={17}/></div><span>No cycles have been added yet</span><button onClick={() => setView('Accreditation cycles')}>Get started <ArrowUpRight size={13}/></button></div></section>
          <section className="data-card"><div className="data-orb orb-one"/><div className="data-orb orb-two"/><div className="data-card-content"><div className="data-icon"><FileText size={17}/></div><p className="eyebrow">BUILT FOR YOUR JOURNEY</p><h2>Better insights start<br/>with better data.</h2><p>Bring your historical accreditation records into one clear, organized workspace.</p><button onClick={() => setView('Institutions')}>Prepare your data <ArrowUpRight size={14}/></button></div><div className="data-decoration"><div className="doc doc-one"><i/><i/><i/></div><div className="doc doc-two"><i/><i/><i/></div><div className="doc doc-three"><span><ArrowDownRight size={20}/></span></div></div></section></div>
        <footer>Â© 2026 PACUCOA Readiness Analytics <span><ShieldCheck size={13}/> Local development prototype Â· No live institutional data</span></footer>
      </>}</div></main>{showLogin && <Login onClose={() => setShowLogin(false)}/>}</div>
}
