import { useState } from 'react'
import {
  Activity,
  ArrowDownToLine,
  ArrowRight,
  BarChart3,
  CalendarDays,
  ChartNoAxesCombined,
  ClipboardList,
  FileBarChart,
  FileText,
  Filter,
  PieChart,
  ShieldCheck,
  X,
} from 'lucide-react'

type ReportType = {
  title: string
  description: string
  category: string
  icon: typeof FileText
}

const reportTypes: ReportType[] = [
  {
    title: 'Institutional Profile',
    description: 'Institution details, colleges, and academic program inventory.',
    category: 'Institution',
    icon: FileBarChart,
  },
  {
    title: 'Program Readiness',
    description: 'Program information and readiness assessment overview.',
    category: 'Programs',
    icon: ClipboardList,
  },
  {
    title: 'Accreditation Status',
    description: 'Accreditation cycles, review schedules, and progress.',
    category: 'Accreditation',
    icon: ShieldCheck,
  },
  {
    title: 'Readiness Summary',
    description: 'Consolidated readiness indicators across assessment areas.',
    category: 'Analytics',
    icon: ChartNoAxesCombined,
  },
]

interface ReportsPageProps {
  onNavigate: (view: 'Accreditation cycles') => void
}

export default function ReportsPage({ onNavigate }: ReportsPageProps) {
  const [period, setPeriod] = useState('All time')
  const [category, setCategory] = useState('All categories')
  const [selectedReport, setSelectedReport] = useState<ReportType | null>(null)
  const [showFilters, setShowFilters] = useState(false)

  const visibleReports = reportTypes.filter(
    (report) => category === 'All categories' || report.category === category,
  )

  return (
    <div className="reports-page">
      <section className="reports-heading">
        <div>
          <div className="reports-eyebrow">
            <ChartNoAxesCombined size={14} /> REPORTING & PERFORMANCE
          </div>
          <h1>Reports & Analytics</h1>
          <p>Review institutional readiness, accreditation progress, and reporting resources.</p>
        </div>
        <button className="reports-outline-button" onClick={() => setShowFilters(!showFilters)}>
          <Filter size={15} /> Filters
        </button>
      </section>

      {showFilters && (
        <section className="reports-filter-panel">
          <label>
            Reporting period
            <select value={period} onChange={(e) => setPeriod(e.target.value)}>
              <option>All time</option>
              <option>This year</option>
              <option>Last 12 months</option>
              <option>This quarter</option>
            </select>
          </label>
          <label>
            Report category
            <select value={category} onChange={(e) => setCategory(e.target.value)}>
              <option>All categories</option>
              <option>Institution</option>
              <option>Programs</option>
              <option>Accreditation</option>
              <option>Analytics</option>
            </select>
          </label>
          <button className="reports-text-button" onClick={() => { setPeriod('All time'); setCategory('All categories') }}>
            Reset filters
          </button>
        </section>
      )}

      <section className="reports-overview-banner">
        <div className="reports-banner-icon"><Activity size={21} /></div>
        <div>
          <strong>Your analytics workspace</strong>
          <span>Reporting indicators will be populated when institutional, program, and accreditation records are available.</span>
        </div>
        <span className="reports-pending-badge">Awaiting data</span>
      </section>

      <section className="reports-metrics">
        <article className="reports-metric-card">
          <div className="reports-metric-top"><span>Institutions</span><BuildingIcon /></div>
          <strong>—</strong>
          <small>Registered institutions</small>
        </article>
        <article className="reports-metric-card">
          <div className="reports-metric-top"><span>Academic programs</span><FileText size={18} /></div>
          <strong>—</strong>
          <small>Programs monitored</small>
        </article>
        <article className="reports-metric-card">
          <div className="reports-metric-top"><span>Accreditation cycles</span><ClipboardList size={18} /></div>
          <strong>—</strong>
          <small>Recorded review cycles</small>
        </article>
        <article className="reports-metric-card">
          <div className="reports-metric-top"><span>Overall readiness</span><Activity size={18} /></div>
          <strong>—</strong>
          <small>Awaiting assessment data</small>
        </article>
      </section>

      <section className="reports-analytics-grid">
        <article className="reports-analytics-card">
          <div className="reports-card-heading">
            <div>
              <h2>Readiness performance</h2>
              <p>Assessment progress across accreditation areas</p>
            </div>
            <BarChart3 size={19} />
          </div>
          <div className="reports-chart-empty">
            <div className="reports-chart-art">
              <div className="reports-chart-ring"><PieChart size={29} /></div>
              <span className="reports-chart-line line-one" />
              <span className="reports-chart-line line-two" />
              <span className="reports-chart-line line-three" />
            </div>
            <strong>No assessment data available</strong>
            <span>Readiness charts will appear when assessment records are available.</span>
          </div>
        </article>

        <article className="reports-analytics-card">
          <div className="reports-card-heading">
            <div>
              <h2>Accreditation progress</h2>
              <p>Distribution of accreditation cycle statuses</p>
            </div>
            <ShieldCheck size={19} />
          </div>
          <div className="reports-progress-empty">
            <div className="reports-progress-icon"><CalendarDays size={26} /></div>
            <strong>No cycle records available</strong>
            <span>Create accreditation cycles to populate this report.</span>
            <button onClick={() => onNavigate('Accreditation cycles')}>
              View accreditation cycles <ArrowRight size={14} />
            </button>
          </div>
        </article>
      </section>

      <section className="reports-library">
        <div className="reports-library-heading">
          <div>
            <h2>Report library</h2>
            <p>Available report templates for your institutional workspace.</p>
          </div>
          <span>{visibleReports.length} templates</span>
        </div>
        <div className="reports-template-grid">
          {visibleReports.map((report) => {
            const Icon = report.icon
            return (
              <article className="reports-template-card" key={report.title}>
                <div className="reports-template-icon"><Icon size={20} /></div>
                <span className="reports-template-category">{report.category}</span>
                <h3>{report.title}</h3>
                <p>{report.description}</p>
                <button onClick={() => setSelectedReport(report)}>
                  View template <ArrowRight size={14} />
                </button>
              </article>
            )
          })}
          {visibleReports.length === 0 && (
            <div className="reports-no-results">No report templates match this category.</div>
          )}
        </div>
      </section>

      {selectedReport && (
        <div className="reports-modal-backdrop" role="presentation" onClick={() => setSelectedReport(null)}>
          <section
            className="reports-preview-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="reports-preview-title"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="reports-modal-heading">
              <div className="reports-template-icon"><selectedReport.icon size={20} /></div>
              <button onClick={() => setSelectedReport(null)} aria-label="Close preview"><X size={18} /></button>
            </div>
            <span className="reports-template-category">{selectedReport.category}</span>
            <h2 id="reports-preview-title">{selectedReport.title}</h2>
            <p>{selectedReport.description}</p>
            <div className="reports-preview-notice">
              <Activity size={17} />
              <div>
                <strong>Preview only</strong>
                <span>This report template is ready for the frontend prototype. Actual report generation requires institutional records and assessment data.</span>
              </div>
            </div>
            <button className="reports-primary-button" onClick={() => setSelectedReport(null)}>
              Close preview
            </button>
          </section>
        </div>
      )}

      <div className="reports-footer-note">
        <span><Activity size={13} /> Reporting period: {period}</span>
        <span><ArrowDownToLine size={13} /> Export functionality will be added after data integration</span>
      </div>
    </div>
  )
}

function BuildingIcon() {
  return <FileBarChart size={18} />
}
