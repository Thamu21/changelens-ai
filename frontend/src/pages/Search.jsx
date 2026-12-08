import { useRef, useEffect, useState } from 'react';
import { request } from '../services/api';
import { Empty, Loading, Notice, PageHeading, SourceMeta } from '../components/ui';

export default function Search() {
  const [query, setQuery] = useState(''); const [topK, setTopK] = useState(5); const [results, setResults] = useState(null); const [error, setError] = useState(''); const [busy, setBusy] = useState(false); const controller = useRef(null);
  useEffect(() => () => controller.current?.abort(), []);
  async function search(e) {
    e.preventDefault(); controller.current?.abort(); const current = new AbortController(); controller.current = current;
    setBusy(true); setError(''); setResults(null);
    try { const result = await request('/search', { method: 'POST', body: { query, top_k: Number(topK) }, signal: current.signal, timeout: 120000 }); if (!current.signal.aborted) setResults(result); }
    catch (e) { if (!current.signal.aborted) setError(e.message); } finally { if (!current.signal.aborted) setBusy(false); }
  }
  return <><PageHeading title="Find the evidence." eyebrow="Semantic search">Search the meaning of your documents, not just matching words.</PageHeading><section className="panel p-4"><form onSubmit={search} className="row g-3 align-items-end"><div className="col-lg-8"><label className="form-label" htmlFor="semantic-query">What are you looking for?</label><input className="form-control form-control-lg" id="semantic-query" value={query} onChange={e => setQuery(e.target.value)} placeholder="How much notice is required for planned leave?" maxLength="2000" required /></div><div className="col-lg-2"><label className="form-label" htmlFor="top-k">Maximum results</label><select id="top-k" className="form-select form-select-lg" value={topK} onChange={e => setTopK(e.target.value)}>{[3, 5, 10, 20].map(n => <option key={n}>{n}</option>)}</select></div><div className="col-lg-2"><button className="btn btn-primary btn-lg w-100" disabled={busy || !query.trim()}>{busy ? 'Searching…' : 'Search'}</button></div></form></section>
    <p className="muted mt-3">Only indexed active versions are searched. Cosine similarity is relatedness, not a confidence percentage.</p>{error && <Notice type="error">{error}</Notice>}{busy && <Loading text="Retrieving source passages…" />}
    {results && <><Notice>{results.limitation}</Notice>{results.results.length ? results.results.map(hit => <article className="panel search-result" key={hit.chunk_id}><div className="d-flex justify-content-between gap-3"><h2>{hit.document_title}</h2><span className="similarity">Cosine {hit.similarity.toFixed(3)}</span></div><blockquote className="source-quote">{hit.text}</blockquote><SourceMeta source={hit} /><details className="mt-3"><summary>Source identifiers</summary><p className="identifier">Version: {hit.version_id}<br />Chunk: {hit.chunk_id}</p></details></article>) : <Empty title="No indexed evidence found">Index relevant document versions and try again. No results do not prove no relationship.</Empty>}</>}
    {!results && !busy && !error && <Empty title="Start with a question or requirement">Results will include exact source excerpts and links to their versions.</Empty>}
  </>;
}
