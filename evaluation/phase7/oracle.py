"""Real stored sources with oracle evidence for isolated reasoning evaluation.

No mock model. The oracle controls candidate selection, not model output.
"""
from contextlib import contextmanager
from hashlib import sha256
from sqlalchemy import create_engine
from app.database.connection import initialize_database, create_session_factory
from app.models.documents import Document, DocumentVersion
from app.models.retrieval import DocumentChunk, VersionIndex
from app.schemas.comparison import ChangeRecord, SourceReference
from .common import passages

@contextmanager
def source_case(case,context='oracle'):
    engine=create_engine('sqlite://')
    initialize_database(engine); sessions=create_session_factory(engine)
    texts={'old':'\n'.join(case['old']),'new':'\n'.join(case['new']),'candidate':case['candidate']}
    snippet=texts['candidate']
    if context=='oracle' and len(snippet)>1600 and case['evidence_spans']: snippet=case['evidence_spans'][0]
    start=texts['candidate'].index(snippet); chunk_id=sha256((case['id']+snippet).encode()).hexdigest()
    try:
        with sessions.begin() as s:
            s.add_all([Document(id='source',title='Changed source',status='extracted'),Document(id='companion',title=case['title'],status='extracted')]); s.flush()
            for key,text in texts.items():
                s.add(DocumentVersion(id=key,document_id='companion' if key=='candidate' else 'source',number=2 if key=='new' else 1,
                    filename='synthetic.txt',file_type='txt',size_bytes=len(text.encode()),content_hash=key,status='extracted',
                    original_text=text,normalized_text=text,passages=passages([text])))
            s.flush()
            s.add(VersionIndex(version_id='candidate',fingerprint='oracle',status='ready',chunk_count=1))
            s.add(DocumentChunk(id=chunk_id,document_id='companion',version_id='candidate',workspace_id='local',ordinal=0,
                passage_id='p0',start=start,end=start+len(snippet),original_text=snippet,normalized_text=snippet,
                page_number=None,section_heading=None,fingerprint='oracle'))
        def ref(key):
            t=texts[key]
            return SourceReference(version_id=key,passage_id='p0',start=0,end=len(t),text=t) if t else None
        change=ChangeRecord(id=case['id'],operation='MODIFIED' if texts['old'] and texts['new'] else 'ADDED' if texts['new'] else 'REMOVED',
            categories=[],meaningful=True,review_required=True,old=ref('old'),new=ref('new'),explanation='Oracle source pair; not comparator output')
        hit=dict(chunk_id=chunk_id,document_id='companion',document_title=case['title'],version_id='candidate',passage_id='p0',
                 start=start,end=start+len(snippet),text=snippet,page_number=None,section_heading=None)
        with sessions() as session: yield session,change,hit
    finally: engine.dispose()
