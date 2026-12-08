import { useEffect, useId, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { upload } from '../services/api';
import { label } from '../services/presentation';

export function Icon({ name, size = 20 }) {
  const paths = {
    dashboard: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
    documents: 'M6 3h8l4 4v14H6z M14 3v5h4 M9 12h6 M9 16h6',
    search: 'M20 20l-5-5 M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0',
    comparisons: 'M4 4h6v16H4z M14 4h6v16h-6z M7 8v4 M5 10h4 M15 10h4',
    analyses: 'M3 17l5-6 4 3 7-10 M3 21h18',
    reports: 'M6 3h12v18H6z M9 7h6 M9 11h6 M9 15h3',
    settings: 'M4 7h16 M4 17h16 M9 4v6 M15 14v6',
    upload: 'M12 16V4 M8 8l4-4 4 4 M4 15v5h16v-5',
    menu: 'M4 6h16 M4 12h16 M4 18h16',
    check: 'M5 12l4 4L19 6',
  };
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name] || paths.documents} /></svg>;
}

export function Badge({ value, children }) {
  const positive = ['extracted', 'ready', 'completed', 'verified', 'ok'];
  const negative = ['failed', 'extraction_failed', 'index_failed', 'HIGH', 'DIRECT_IMPACT'];
  const tone = positive.includes(value) ? 'positive' : negative.includes(value) ? 'negative' : ['MEDIUM', 'POTENTIAL_IMPACT', 'INSUFFICIENT_EVIDENCE'].includes(value) ? 'warning' : 'neutral';
  return <span className={`status-badge ${tone}`}>{children || label(value)}</span>;
}
export function Notice({ children, type = 'info' }) { return <div className={`notice ${type}`} role={type === 'error' ? 'alert' : 'status'}>{children}</div>; }
export function Loading({ text = 'Loading workspace…' }) { return <div className="state-panel" role="status"><span className="loading-ring" aria-hidden="true" />{text}</div>; }
export function Empty({ title, children, action }) { return <div className="state-panel"><div className="empty-icon"><Icon name="documents" size={26} /></div><h3>{title}</h3><p>{children}</p>{action}</div>; }
export function PageHeading({ eyebrow, title, children, action }) { return <div className="page-heading"><div><div className="eyebrow">{eyebrow || 'Your local workspace'}</div><h1>{title}</h1><p>{children}</p></div><div className="heading-actions">{action}</div></div>; }
export function ResourceState({ resource, children }) {
  if (resource.loading) return <Loading />;
  if (resource.error && !resource.data) return <Notice type="error">{resource.error} <button className="btn btn-sm btn-outline-secondary ms-2" onClick={resource.refresh}>Retry</button></Notice>;
  return <>{resource.error && <Notice type="error">Refresh failed: {resource.error} Displayed data may be stale.</Notice>}{children}</>;
}

export function UploadForm({ documentId, onSuccess }) {
  const fileId = useId(); const titleId = useId();
  const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  async function submit(event) {
    event.preventDefault(); const form = event.currentTarget; const file = form.elements.file.files[0];
    if (!file) return;
    setBusy(true); setError('');
    try { const result = await upload(file, form.elements.title?.value, documentId); form.reset(); onSuccess(result); }
    catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  return <form className="upload-form" onSubmit={submit}>
    <div className="section-heading"><Icon name="upload" /><h2>{documentId ? 'Add a new version' : 'Upload a document'}</h2></div>
    <p className="muted">PDF, DOCX or UTF-8 TXT. Files stay on this computer. The backend validates size and content.</p>
    {error && <Notice type="error">{error}</Notice>}
    <div className="row g-3 align-items-end">
      {!documentId && <div className="col-lg-4"><label htmlFor={titleId} className="form-label">Document title <span className="muted">(optional)</span></label><input id={titleId} name="title" className="form-control" maxLength="255" disabled={busy} /></div>}
      <div className={documentId ? 'col-lg-9' : 'col-lg-5'}><label htmlFor={fileId} className="form-label">Choose file</label><input id={fileId} name="file" className="form-control" type="file" accept=".pdf,.docx,.txt" required disabled={busy} /></div>
      <div className="col-lg-3"><button className="btn btn-primary w-100" disabled={busy}>{busy ? 'Uploading…' : documentId ? 'Upload version' : 'Upload document'}</button></div>
    </div>
  </form>;
}

export function ConfirmDialog({ title, children, onConfirm, onClose, busy, error }) {
  const ref = useRef(); const titleId = useId();
  useEffect(() => { const dialog = ref.current; dialog.showModal(); return () => { if (dialog.open) dialog.close(); }; }, []);
  return <dialog ref={ref} className="confirm-dialog" aria-labelledby={titleId} onCancel={e => { e.preventDefault(); if (!busy) onClose(); }}>
    <h2 id={titleId}>{title}</h2><div>{children}</div>{error && <Notice type="error">{error}</Notice>}
    <div className="d-flex justify-content-end gap-2 mt-4"><button autoFocus className="btn btn-outline-secondary" disabled={busy} onClick={onClose}>Cancel</button><button className="btn btn-danger" disabled={busy} onClick={onConfirm}>{busy ? 'Deleting…' : 'Delete document'}</button></div>
  </dialog>;
}

export function SourceMeta({ source }) {
  return <div className="source-meta"><span>{source.passage_id}</span>{source.page_number != null && <span>Page {source.page_number}</span>}{source.section_heading && <span>{source.section_heading}</span>}<span>Characters {source.start}–{source.end}</span><Link to={`/documents/${source.document_id}?version=${source.version_id}`}>View source version</Link></div>;
}
