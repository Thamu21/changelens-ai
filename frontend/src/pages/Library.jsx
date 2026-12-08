import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useResource } from '../hooks/useResource';
import { request } from '../services/api';
import { date } from '../services/presentation';
import { Badge, ConfirmDialog, Empty, PageHeading, ResourceState, UploadForm } from '../components/ui';

function VersionMetadata({ id }) {
  const resource = useResource(`/documents/${id}/versions`);
  return <><td>{resource.loading ? 'Checking…' : resource.error ? <button className="text-button" title={resource.error} onClick={resource.refresh}>Retry metadata</button> : resource.data?.at(-1)?.file_type.toUpperCase() || 'None'}</td><td>{resource.loading ? '…' : resource.error ? 'Unavailable' : resource.data.length}</td></>;
}

export default function Library() {
  const [query, setQuery] = useState(''); const [search, setSearch] = useState(''); const [offset, setOffset] = useState(0); const [filter, setFilter] = useState('all');
  const [deleting, setDeleting] = useState(null); const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  const resource = useResource(`/documents?offset=${offset}&limit=20&q=${encodeURIComponent(search)}`); const navigate = useNavigate();
  const rows = (resource.data || []).filter(doc => filter === 'all' || doc.status === filter);
  async function remove() {
    setBusy(true); setError('');
    try { await request(`/documents/${deleting.id}`, { method: 'DELETE', timeout: 120000 }); setDeleting(null); resource.refresh(); }
    catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  return <><PageHeading title="Document library">The source of truth for your changing knowledge.</PageHeading>
    <section className="panel mb-4"><UploadForm onSuccess={version => navigate(`/documents/${version.document_id}?version=${version.id}`)} /></section>
    <section className="panel"><div className="toolbar"><form className="search-form" onSubmit={e => { e.preventDefault(); setSearch(query); setOffset(0); }}><label className="visually-hidden" htmlFor="library-search">Search document titles</label><input id="library-search" className="form-control" placeholder="Search document titles…" value={query} onChange={e => setQuery(e.target.value)} maxLength="255" /><button className="btn btn-outline-secondary">Search</button></form><div><label className="visually-hidden" htmlFor="library-filter">Processing status on this page</label><select id="library-filter" className="form-select" value={filter} onChange={e => setFilter(e.target.value)}><option value="all">All processing states</option><option value="extracted">Extracted</option><option value="extraction_failed">Extraction failed</option><option value="processing">Processing</option></select></div></div>
      <ResourceState resource={resource}>{rows.length ? <div className="table-responsive"><table className="table align-middle"><thead><tr><th>Document</th><th>Latest format</th><th>Versions</th><th>Processing</th><th>Updated</th><th><span className="visually-hidden">Actions</span></th></tr></thead><tbody>{rows.map(doc => <tr key={doc.id}><td><Link className="document-title" to={`/documents/${doc.id}`}>{doc.title}</Link><small className="d-block muted">Open for source preview and indexing</small></td><VersionMetadata id={doc.id} /><td><Badge value={doc.status} /></td><td>{date(doc.updated_at)}</td><td><button className="btn btn-sm btn-outline-danger" onClick={() => { setDeleting(doc); setError(''); }}>Delete<span className="visually-hidden"> {doc.title}</span></button></td></tr>)}</tbody></table></div> : <Empty title="No matching documents">Try another search or upload a document. Status filtering applies to the current page.</Empty>}</ResourceState>
      <div className="pagination-bar"><span>Showing page {offset / 20 + 1} · up to 20 documents</span><div className="d-flex gap-2"><button className="btn btn-sm btn-outline-secondary" disabled={offset === 0 || resource.loading} onClick={() => setOffset(n => n - 20)}>Previous</button><button className="btn btn-sm btn-outline-secondary" disabled={resource.loading || (resource.data?.length || 0) < 20} onClick={() => setOffset(n => n + 20)}>Next</button></div></div>
    </section>
    {deleting && <ConfirmDialog title={`Delete “${deleting.title}”?`} busy={busy} error={error} onConfirm={remove} onClose={() => setDeleting(null)}><p>This permanently removes all versions, files and indexes. Comparisons and analyses that depend on this document will also be removed. This cannot be undone.</p></ConfirmDialog>}
  </>;
}
