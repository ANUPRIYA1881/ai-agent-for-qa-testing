import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Bug, Play, Globe, CheckCircle2, XCircle, Clock3, ExternalLink } from 'lucide-react';
import './style.css';

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';
function App() {
  const [url, setUrl] = useState('https://example.com');
  const [goal, setGoal] = useState('Check that the page loads and contains the main heading');
  const [maxSteps, setMaxSteps] = useState(6);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [report, setReport] = useState(null);

  async function startTest(e) {
    e.preventDefault(); setLoading(true); setError(''); setReport(null);
    try {
      const response = await fetch(`${API}/api/test-run`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, goal, max_steps: Number(maxSteps) })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Test run failed');
      setReport(data);
    } catch (err) { setError(err.message || 'Could not connect to backend'); }
    finally { setLoading(false); }
  }

  const passed = report?.results.filter(r => r.status === 'passed').length || 0;
  const failed = report?.results.filter(r => r.status === 'failed').length || 0;
  return <main className="app-shell">
    <nav className="topbar"><div className="brand"><span className="brand-mark"><Bug size={19}/></span> QA<span className="brand-muted">/AGENT</span></div><span className="version">MVP · 0.1</span></nav>
    <section className="hero"><div className="eyebrow"><span className="pulse"/> AUTONOMOUS WEB TESTING</div><h1>Find the bugs<br/><em>before users do.</em></h1><p className="subhead">Describe what to test. The agent plans the checks, runs them in a real browser, and returns evidence.</p></section>
    <section className="workspace">
      <form className="panel config-panel" onSubmit={startTest}>
        <div className="panel-heading"><div><span className="section-label">01 / CONFIGURE</span><h2>Test target</h2></div><Globe size={21}/></div>
        <label>Website URL</label><input type="url" value={url} onChange={e=>setUrl(e.target.value)} required placeholder="https://your-site.com"/>
        <label>What should we test?</label><textarea value={goal} onChange={e=>setGoal(e.target.value)} required minLength={5} rows={5} placeholder="Example: Check product search and verify that results appear"/>
        <div className="step-row"><label htmlFor="steps">Maximum test steps</label><select id="steps" value={maxSteps} onChange={e=>setMaxSteps(e.target.value)}>{[3,5,6,8,10,12,15].map(n=><option key={n} value={n}>{n} steps</option>)}</select></div>
        <button className="run-button" disabled={loading}>{loading ? <><span className="spinner"/> Running browser tests...</> : <><Play size={17} fill="currentColor"/> Run test agent</>}</button>
        <p className="note">Only test websites you own or have permission to assess. This MVP performs limited, non-destructive actions.</p>
        {error && <div className="error-box">{error}</div>}
      </form>
      <section className="panel results-panel"><div className="panel-heading"><div><span className="section-label">02 / REPORT</span><h2>Run results</h2></div><span className={`status-chip ${report?'complete':''}`}>{report?'COMPLETED':'AWAITING RUN'}</span></div>
        {!report ? <div className="empty-state"><div className="empty-icon"><Bug size={28}/></div><h3>No test run yet</h3><p>Configure a target and start the agent. Results and evidence will appear here.</p><div className="empty-lines"><i/><i/><i/></div></div> : <>
          <div className="metrics"><div><span>Passed</span><strong className="green">{passed}</strong></div><div><span>Failed</span><strong className="red">{failed}</strong></div><div><span>Duration</span><strong>{report.duration_seconds}<small>s</small></strong></div></div>
          <div className="tested-url"><Globe size={14}/><a href={report.url} target="_blank" rel="noreferrer">{report.url}<ExternalLink size={12}/></a></div>
          <div className="result-list">{report.results.map(r=><article className="result-item" key={r.step}><div className="result-icon">{r.status==='passed'?<CheckCircle2 className="green" size={18}/>:<XCircle className="red" size={18}/>}</div><div className="result-copy"><div className="result-title">{r.description || r.action}<span className={`result-status ${r.status}`}>{r.status.toUpperCase()}</span></div><p>{r.details}</p></div></article>)}</div>
          {report.screenshot_url && <div className="evidence"><h3>Failure evidence</h3><a href={`${API}${report.screenshot_url}`} target="_blank" rel="noreferrer">Open screenshot <ExternalLink size={13}/></a></div>}
          <div className="plan"><h3>AI test plan</h3>{report.plan.map((p,i)=><div key={i}><span>{String(i+1).padStart(2,'0')}</span>{p.description || p.action}</div>)}</div>
        </>}
      </section>
    </section>
    <footer><span>AI WEBSITE QA AGENT</span><span><Clock3 size={13}/> Evidence-first testing</span></footer>
  </main>;
}

createRoot(document.getElementById('root')).render(<App/>);
