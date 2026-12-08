import { createContext, useContext, useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import { useResource } from '../hooks/useResource';
import { Icon } from './ui';

const Health = createContext(null);
export const useHealth = () => useContext(Health);
const links = [['/', 'Overview', 'dashboard'], ['/documents', 'Document library', 'documents'], ['/search', 'Semantic search', 'search'], ['/comparisons', 'Version comparisons', 'comparisons'], ['/analyses', 'Impact analyses', 'analyses'], ['/reports', 'Reports', 'reports'], ['/settings', 'System status', 'settings']];

export default function Layout() {
  const health = useResource('/health', 30000); const models = useResource('/models/status', 30000);
  const [open, setOpen] = useState(false); const location = useLocation();
  useEffect(() => { setOpen(false); requestAnimationFrame(() => document.querySelector('main')?.focus()); }, [location.pathname]);
  const closeMenu = () => { setOpen(false); requestAnimationFrame(() => document.querySelector('.topbar .menu-toggle')?.focus()); };
  useEffect(() => {
    if (!open) return;
    document.querySelector('.sidebar nav a')?.focus();
    const escape = e => { if (e.key === 'Escape') closeMenu(); };
    document.addEventListener('keydown', escape);
    return () => document.removeEventListener('keydown', escape);
  }, [open]);
  const backendOk = !health.error && health.data?.status === 'ok';
  const modelOk = !models.error && models.data?.available;
  return <Health.Provider value={{ health, models, backendOk, modelOk }}>
    <a href="#main" className="skip-link">Skip to content</a>
    <div className="app-shell">
      <aside className={`sidebar ${open ? 'open' : ''}`} id="sidebar">
        <button className="btn menu-toggle sidebar-close" aria-label="Close navigation" onClick={closeMenu}>Close</button>
        <NavLink to="/" className="brand" aria-label="ChangeLens AI home"><span className="brand-mark">C<span /></span><div>ChangeLens<span className="brand-ai">AI</span><small>DOCUMENT INTELLIGENCE</small></div></NavLink>
        <div className="workspace-label"><span className="workspace-avatar">L</span><div>Local workspace<small>Private by design</small></div></div>
        <div className="nav-label">WORKSPACE</div>
        <nav aria-label="Main navigation">{links.map(([to, name, icon]) => <NavLink key={to} to={to} end={to === '/'}><Icon name={icon} /><span>{name}</span></NavLink>)}</nav>
        <div className="sidebar-footer"><span className="local-indicator" />Local-first analysis<p>Your documents stay on your computer.</p><small>Built with Llama</small></div>
      </aside>
      {open && <button className="nav-backdrop" aria-label="Close navigation" onClick={closeMenu} />}
      <div className="workspace-main" inert={open ? '' : undefined}>
        <header className="topbar"><div className="d-flex align-items-center gap-3"><button className="btn menu-toggle" aria-label={open ? 'Close navigation' : 'Open navigation'} aria-expanded={open} aria-controls="sidebar" onClick={() => setOpen(!open)}><Icon name="menu" /></button><span className="topbar-label">Workspace / <strong>{links.find(([path]) => path !== '/' && location.pathname.startsWith(path))?.[1] || 'Overview'}</strong></span></div><div className="health-indicators" aria-live="polite"><span><i className={backendOk ? 'online' : 'offline'} />Backend {health.loading ? 'checking' : backendOk ? 'online' : 'unavailable'}</span><span><i className={modelOk ? 'online' : 'offline'} />Ollama {models.loading ? 'checking' : modelOk ? 'ready' : 'unavailable'}</span></div></header>
        <main id="main" tabIndex="-1"><Outlet /></main>
        <footer className="workspace-footer">ChangeLens AI <span>Evidence first. Human judgment always.</span></footer>
      </div>
    </div>
  </Health.Provider>;
}
