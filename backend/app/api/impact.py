import json
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Query, Request, Response

from app.reporting.impact import readable
from app.schemas.impact import AnalysisRequest, AnalysisStatus, Finding, ImpactReport

router=APIRouter()


@router.get('/models/status')
def models_status(request:Request):
    return request.app.state.analyses.llm.status()


@router.post('/analyses',response_model=AnalysisStatus,status_code=202)
def create_analysis(body:AnalysisRequest,request:Request):
    return request.app.state.analyses.submit(str(body.comparison_id))


@router.get('/analyses',response_model=list[AnalysisStatus])
def analyses(request:Request,offset:int=Query(0,ge=0),limit:int=Query(50,ge=1,le=100)):
    return request.app.state.analyses.list(offset,limit)


@router.get('/analyses/{analysis_id}',response_model=AnalysisStatus)
def analysis(analysis_id:UUID,request:Request):
    return request.app.state.analyses.get(str(analysis_id))


@router.get('/analyses/{analysis_id}/findings',response_model=list[Finding])
def findings(analysis_id:UUID,request:Request):
    return request.app.state.analyses.report(str(analysis_id)).findings


@router.get('/reports/{analysis_id}',response_model=ImpactReport)
def report(analysis_id:UUID,request:Request):
    return request.app.state.analyses.report(str(analysis_id))


@router.get('/reports/{analysis_id}/export')
def export(analysis_id:UUID,request:Request,format:Literal['json','txt']='json'):
    result=request.app.state.analyses.report(str(analysis_id))
    content=json.dumps(result.model_dump(),indent=2,ensure_ascii=False) if format=='json' else readable(result)
    return Response(content,media_type='application/json' if format=='json' else 'text/plain',
                    headers={'Content-Disposition':f'attachment; filename="impact-{analysis_id}.{format}"','X-Content-Type-Options':'nosniff'})
