from pathlib import Path
from threading import Lock
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import delete, select
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine

from app.api.comparison import router
from app.core.config import Settings
from app.database.connection import initialize_database, create_session_factory, SchemaState
from app.intelligence.comparison import compare
from app.models.documents import Document, DocumentVersion
from app.models.comparison import Comparison, DetectedChange
from app.services.comparison import ComparisonService


def passages(text, heading=None):
    return [{"identifier":"p1","original_text":text,"section_heading":heading,"page_number":None}]


def diff(a,b,**kwargs):
    return compare("old","new",passages(a),passages(b),**kwargs)


def test_leave_deadline_preserves_exact_values_and_edits():
    a="Employees must request planned leave at least 15 days in advance."
    b=a.replace("15","30")
    change=diff(a,b)[0]
    assert change.operation=="MODIFIED"
    assert {"NUMERICAL_CHANGE","CHANGED_DEADLINE","REQUIREMENT_MODIFICATION"} <= set(change.categories)
    assert change.old.text==a and change.new.text==b
    assert change.old_values==["15"] and change.new_values==["30"]
    e=change.edits[0]
    assert a[e.old_start:e.old_end]=="15" and b[e.new_start:e.new_end]=="30"
    assert diff(a,b)[0].id==change.id


@pytest.mark.parametrize("a,b,category",[
    ("Employees must comply.","Employees must not comply.","POTENTIAL_CONTRADICTION"),
    ("Managers must approve leave.","Directors must approve leave.","POSSIBLE_RESPONSIBILITY_CHANGE"),
    ("Release is on 2026-12-01.","Release is on 2026-12-02.","CHANGED_DATE"),
    ("Budget limit is 15.5%.","Budget limit is 20.5%.","CHANGED_THRESHOLD_OR_VALUE"),
    ("Staff may request access.","Staff must request access.","REQUIREMENT_MODIFICATION"),
])
def test_classifications(a,b,category):
    assert category in diff(a,b)[0].categories
    assert diff(a,b)[0].meaningful


def test_whitespace_cosmetic_but_punctuation_and_case_require_review():
    change=diff("Leave  is allowed.","Leave is allowed.")[0]
    assert change.categories==["COSMETIC"] and not change.meaningful
    assert diff("Leave is allowed.","Leave is allowed!")[0].meaningful
    assert diff("API key", "api key")[0].meaningful


def test_added_removed_and_identical():
    assert diff("", "Staff must register.")[0].categories==["NEW_REQUIREMENT"]
    assert diff("Staff must register.", "")[0].categories==["REMOVED_REQUIREMENT"]
    assert diff("Identical source.","Identical source.")==[]


def test_reorder_not_confused_with_insertion_and_duplicate_occurrences():
    a=[{"identifier":str(i),"original_text":t} for i,t in enumerate(["Alpha policy","Beta policy"])]
    moved=compare("o","n",a,list(reversed(a)))
    assert len(moved)==2 and all(c.operation=="REORDERED" for c in moved)
    added=compare("o","n",a,[{"identifier":"extra","original_text":"Extra material"}]+a)
    assert len(added)==1 and added[0].operation=="ADDED"
    assert len(compare("o","n",a+[a[0]],a))==1


def test_heading_context_and_exact_offsets_in_second_sentence():
    assert "SECTION_CONTEXT_CHANGE" in compare("o","n",passages("Leave is allowed.","A"),passages("Leave is allowed.","B"))[0].categories
    a="Heading.\nEmployees must apply 15 days before travel."
    b=a.replace("15","30")
    c=diff(a,b)[0]
    assert a[c.old.start:c.old.end]==c.old.text
    assert b[c.new.start:c.new.end]==c.new.text
    assert c.old.start>0 and c.old.page_number is None


class FakeSemantic:
    fingerprint="test-semantic"
    def encode(self,texts):
        return [[1.0,0.0] for _ in texts]


def test_semantics_cannot_hide_changed_numbers_or_negation():
    c=diff("Staff must apply 15 days early.","Staff must not apply 30 days early.",embedder=FakeSemantic())[0]
    assert c.semantic_similarity==1
    assert c.meaningful and "NUMERICAL_CHANGE" in c.categories and "POTENTIAL_CONTRADICTION" in c.categories


def test_semantic_rewording_is_uncertain_and_optional():
    c=diff("Keep your credentials private.","Protect account secrets.",embedder=FakeSemantic())[0]
    assert c.categories==["POSSIBLE_REWORDING"] and c.review_required
    assert {c.operation for c in diff("Keep your credentials private.","Protect account secrets.")}=={"ADDED","REMOVED"}


@pytest.mark.parametrize("text,limit",[("A. B. C.",2),("x"*4001,300)])
def test_resource_bounds(text,limit):
    with pytest.raises(ValueError):
        diff(text,"",max_units=limit)


@pytest.fixture
def service():
    # Share a single in-memory database across the HTTP test's worker thread.
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    with engine.connect() as c: c.exec_driver_sql("PRAGMA foreign_keys=ON")
    initialize_database(engine)
    sessions=create_session_factory(engine)
    def lookup(model,key):
        with sessions() as s:
            value=s.get(model,key)
            if value is None: raise HTTPException(404,"Missing source")
            return value
    documents=SimpleNamespace(lock=Lock(),sessions=sessions,document=lambda key:lookup(Document,key),version=lambda key:lookup(DocumentVersion,key))
    doc,old,new=[str(uuid4()) for _ in range(3)]
    with sessions.begin() as s:
        s.add(Document(id=doc,title="Leave",workspace_id="local",status="extracted")); s.flush()
        for number,key,days in [(1,old,15),(2,new,30)]:
            text=f"Employees must request leave {days} days in advance."
            s.add(DocumentVersion(id=key,document_id=doc,number=number,filename="leave.txt",file_type="txt",size_bytes=len(text),content_hash=key,status="extracted",passages=passages(text),original_text=text,normalized_text=text))
    yield ComparisonService(documents,FakeSemantic(),Settings(_env_file=None)),doc,old,new
    engine.dispose()


def test_api_persistence_idempotence_and_cascade(service):
    svc,doc,old,new=service
    app=FastAPI(); app.include_router(router); app.state.comparisons=svc
    with TestClient(app) as client:
        body={"old_version_id":old,"new_version_id":new}
        r=client.post(f"/documents/{doc}/compare",json=body)
        assert r.status_code==200, r.text
        data=r.json(); assert data["total_changes"]==data["meaningful_changes"]==1
        assert client.get('/comparisons/'+data['id']).json()==data
        assert client.post(f"/documents/{doc}/compare",json=body).json()==data
        assert client.post(f"/documents/{doc}/compare",json={**body,"unexpected":1}).status_code==422
        assert client.post(f"/documents/{doc}/compare",json={"old_version_id":"bad","new_version_id":new}).status_code==422
    with svc.documents.sessions.begin() as s:
        assert len(list(s.scalars(select(Comparison))))==1
        s.execute(delete(Document).where(Document.id==doc))
    with svc.documents.sessions() as s:
        assert list(s.scalars(select(Comparison)))==list(s.scalars(select(DetectedChange)))==[]


@pytest.mark.parametrize("mode,code",[("same",422),("reversed",422),("missing",404),("failed",409),("workspace",404)])
def test_invalid_comparison(service,mode,code):
    svc,doc,old,new=service
    if mode=="same": new=old
    if mode=="reversed": old,new=new,old
    if mode=="missing": old=str(uuid4())
    if mode in {"failed","workspace"}:
        with svc.documents.sessions.begin() as s:
            row=s.get(DocumentVersion,new)
            if mode=="failed": row.status="extraction_failed"
            else: row.workspace_id="other"
    with pytest.raises(HTTPException) as e: svc.run(doc,old,new)
    assert e.value.status_code==code


def test_model_failure_does_not_persist_and_deterministic_still_works(service):
    svc,doc,old,new=service
    def fail(_): raise RuntimeError("private local path")
    svc.embedder.encode=fail
    with pytest.raises(HTTPException) as e: svc.run(doc,old,new,True)
    assert e.value.status_code==503 and "private" not in e.value.detail
    with svc.documents.sessions() as s: assert list(s.scalars(select(Comparison)))==[]
    assert svc.run(doc,old,new).total_changes==1


def test_revision_three_upgrade_preserves_sources(service):
    svc,doc,old,new=service
    with svc.documents.sessions.begin() as s: s.get(SchemaState,1).revision=3
    initialize_database(svc.documents.sessions.kw['bind'])
    assert svc.run(doc,old,new).total_changes==1


def test_semantic_comparison_respects_llm_memory_reservation(service):
    svc,doc,old,new=service
    svc.embedder.suspended=True
    with pytest.raises(HTTPException) as exc: svc.run(doc,old,new,True)
    assert exc.value.status_code==409
    assert svc.run(doc,old,new,False).total_changes==1
