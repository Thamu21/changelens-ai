import { useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import { useResource } from '../hooks/useResource';
import { request } from '../services/api';
import { date } from '../services/presentation';
import { Badge, Empty, Notice, PageHeading, ResourceState, UploadForm } from '../components/ui';

function VersionRow({ version, selected, choose }) {
  const index = useResource(`/versions/${version.id}/index`);
  return <tr className={selected ? 'selected-row' : ''}><td><button className="text-button" onClick={choose}>Version {version.number}</button><small className="d-block muted">{version.filename}</small></td><td>{version.file_type.toUpperCase()}</td><td><Badge value={version.status} /></td><td>{index.loading ? 'Checking…' : index.error ? <span title={index.error}>Unavailable</span> : <Badge value={index.data?.status} />}</td><td>{date(version.created_at)}</td></tr>;
}

export default function DocumentDetail() {
  const { id } = useParams(); const [params, setParams] = useSearchParams();
  const document = useResource(`/documents/${id}`); const versions = useResource(`/documents/${id}/versions`);
  const selected = params.get('version') || versions.data?.at(-1)?.id;
  const version = useResource(selected ? `/versions/${selected}` : null);
  const index = useResource(selected ? `/versions/${selected}/index` : null);
  const [busy, setBusy] = useState(false); const [message, setMessage] = useState(''); const [error, setError] = useState(''); const [indexRevision, setIndexRevision] = useState(0);
  const owned = versions.data?.some(v => v.id === selected);
  async function doIndex() {
    setBusy(true); setMessage(''); setError('');
    try { const result = await request(`/versions/${selected}/index`, { method: 'POST', timeout: 180000 }); setMessage(`Index ${result.status}: ${result.chunk_count} source chunks.${result.reused ? ' Existing index reused.' : ''}`); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); index.refresh(); setIndexRevision(n => n + 1); }
  }
  return <><PageHeading eyebrow="Document workspace" title={document.data?.title || 'Document details'} action={<Link className="btn btn-primary" to={`/comparisons?document=${id}`}>Compare versions</Link>}>Version history, exact extracted text, and retrieval readiness.</PageHeading>
    <ResourceState resource={document}>
      <section className="panel mb-4"><UploadForm documentId={id} onSuccess={v => { setParams({ version: v.id }); versions.refresh(); document.refresh(); setMessage('Version uploaded. Review its extraction status before indexing.'); }} /></section>
      {message && <Notice type="success">{message}</Notice>}{error && <Notice type="error">{error}</Notice>}
      <section className="panel mb-4"><div className="panel-heading"><h2>Version history</h2><span className="muted">{versions.data?.length ?? '—'} versions</span></div><ResourceState resource={versions}>{versions.data?.length ? <div className="table-responsive"><table className="table align-middle"><thead><tr><th>Version</th><th>Format</th><th>Extraction</th><th>Index</th><th>Uploaded</th></tr></thead><tbody>{versions.data.map(v => <VersionRow key={`${v.id}-${indexRevision}`} version={v} selected={v.id === selected} choose={() => { setParams({ version: v.id }); setError(''); setMessage(''); }} />)}</tbody></table></div> : <Empty title="No versions available">Upload a version to continue.</Empty>}</ResourceState></section>
      {selected && !owned && !versions.loading ? <Notice type="error">This version does not belong to this document.</Notice> : owned && <section className="panel"><div className="panel-heading"><div><h2>Source preview</h2><p className="muted mb-0">Original extracted text · no AI rewriting</p></div><div className="d-flex gap-2 align-items-center flex-wrap"><Badge value={index.data?.status || 'not_indexed'} /><button className="btn btn-outline-secondary" disabled={busy} onClick={index.refresh}>Refresh index status</button><button className="btn btn-primary" disabled={busy || version.data?.status !== 'extracted'} onClick={doIndex}>{busy ? 'Indexing…' : 'Index this version'}</button></div></div>
      <ResourceState resource={version}>{version.data && <div className="p-4">{index.error && <Notice type="error">Index status unavailable: {index.error}</Notice>}{version.data.extraction_error && <Notice type="error">{version.data.extraction_error}</Notice>}{index.data?.error && <Notice type="error">{index.data.error}</Notice>}<dl className="metadata-grid"><div><dt>Version</dt><dd>{version.data.number}</dd></div><div><dt>File</dt><dd>{version.data.filename}</dd></div><div><dt>Size</dt><dd>{(version.data.size_bytes / 1024).toFixed(1)} KB</dd></div><div><dt>Source passages</dt><dd>{version.data.passages.length}</dd></div></dl><details className="mb-3"><summary>Extraction limitations and identifiers</summary><ul>{version.data.limitations.map((x, i) => <li key={i}>{x}</li>)}</ul><p className="identifier">Version: {version.data.id}<br />SHA-256: {version.data.content_hash}</p></details>{version.data.original_text ? <pre className="source-preview">{version.data.original_text}</pre> : <Empty title="No extracted text">Review the extraction status and error above.</Empty>}</div>}</ResourceState>
      </section>}
    </ResourceState>
  </>;
}
