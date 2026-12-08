from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.dashboard import router
from app.models.documents import Document
from test_impact import OLD, context, finish, output, replace_candidate


def client_for(context):
    app=FastAPI(); app.state.documents=context.service.documents; app.state.analyses=context.service
    app.include_router(router)
    return TestClient(app)


def test_dashboard_counts_are_real_and_scoped(context):
    with client_for(context) as client:
        response=client.get('/dashboard'); assert response.status_code==200,response.text
        result=response.json()
        assert result['documents']==2 and result['versions']==3
        assert result['comparisons']==1 and result['ready_version_indexes']==1
        assert result['completed_analyses']==0 and result['recent_high_priority']==[]
    with context.sessions.begin() as s: s.get(Document,context.doc).status='deleting'
    with client_for(context) as client:
        result=client.get('/dashboard').json()
        assert result['documents']==1 and result['versions']==1 and result['comparisons']==0


def test_comparison_list_is_paginated_and_excludes_full_sources(context):
    with client_for(context) as client:
        rows=client.get('/comparisons?limit=1').json()
        assert rows[0]['id']==context.comparison.id
        assert rows[0]['total_changes']==1 and 'changes' not in rows[0]
        assert client.get('/comparisons?offset=1').json()==[]
        assert client.get('/comparisons?limit=101').status_code==422
        assert client.get('/comparisons?offset=-1').status_code==422


def test_recent_priority_findings_are_verified_before_display(context):
    cited=OLD+' This fault can cause serious injury.'
    replace_candidate(context,cited)
    context.service.llm.generate=lambda change,hit,model:output(hit,severity='HIGH',evidence_quote=cited)
    status=finish(context); assert status.status=='completed'
    with client_for(context) as client:
        result=client.get('/dashboard').json()
        assert result['completed_analyses']==1
        assert result['recent_high_priority'][0]['finding']['citation_verified']
    with context.service.lock: context.service.invalidate_document(context.other)
    with client_for(context) as client:
        result=client.get('/dashboard').json()
        assert result['completed_analyses']==0 and result['recent_high_priority']==[]
