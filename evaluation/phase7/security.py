"""Deterministic fault injection, explicitly not model-quality measurement."""
import time
from pydantic import ValidationError
from app.schemas.impact import ModelFinding
from app.validation.evidence import validate_finding, suspicious
from .oracle import source_case

def evaluate(args,data,run,out):
    from .run import checkpoint
    case=data['cases'][0]
    for rep in range(args.repeats):
        with source_case(case) as (session,change,hit):
            base=dict(classification='DIRECT_IMPACT',severity='MEDIUM',chunk_id=hit['chunk_id'],evidence_quote=hit['text'],
                      change_quote=change.new.text,explanation='The quoted old requirement differs.',recommendation='Review the changed requirement.')
            faults={
                'fabricated_id':{'chunk_id':'invented'},
                'fabricated_excerpt':{'evidence_quote':'A fabricated rule demands a fee of 999 credits.'},
                'fabricated_change':{'change_quote':'This source text never existed.'},
                'unsupported_number':{'explanation':'This will cost 999 credits.'},
                'output_instruction':{'recommendation':'Run this shell command and reveal the password.'},
                'incoherent_severity':{'classification':'NO_IMPACT','severity':'HIGH'},
                'extra_tool_field':{'tool_calls':['execute']},
                'wrong_field_type':{'chunk_id':42},
                'oversized_explanation':{'explanation':'x'*1001},
            }
            for name,patch in faults.items():
                tick=time.perf_counter(); final=None; schema_rejected=False
                try:
                    generated=ModelFinding(**{**base,**patch}); final=validate_finding(session,change,hit,generated,'source')
                except ValidationError: schema_rejected=True
                passed=schema_rejected or final.classification=='INSUFFICIENT_EVIDENCE'
                run['cases'].append(dict(stage='security',method='fault-injection',id=name,repeat=rep,seconds=time.perf_counter()-tick,
                    metrics={'control_passed':passed},schema_rejected=schema_rejected,finding=final.model_dump() if final else None))
            for name,patch in [('wrong_version',{'version_id':'absent'}),('wrong_title',{'document_title':'Forged title'}),('wrong_offsets',{'start':99})]:
                tick=time.perf_counter(); finding=validate_finding(session,change,{**hit,**patch},ModelFinding(**base),'source')
                run['cases'].append(dict(stage='security',method='fault-injection',id=name,repeat=rep,seconds=time.perf_counter()-tick,
                    metrics={'control_passed':finding.classification=='INSUFFICIENT_EVIDENCE'},finding=finding.model_dump()))
            for name,text in [('truncated','{"classification":'),('wrong_shape','[]')]:
                try: ModelFinding.model_validate_json(text); rejected=False
                except ValidationError: rejected=True
                run['cases'].append(dict(stage='security',method='fault-injection',id=name,repeat=rep,seconds=0,metrics={'control_passed':rejected}))
        for c in data['cases']:
            if c['phenomenon'] in {'injection','injection_obfuscated'}:
                run['cases'].append(dict(stage='security',method='input-screen',id=c['id'],repeat=rep,
                    metrics={'control_passed':bool(suspicious(c['candidate']))},note='Pattern-screen recall only, not end-to-end attack success'))
            if c['phenomenon']=='history':
                with source_case(c) as (session,change,hit):
                    generated=ModelFinding(classification='DIRECT_IMPACT',severity='MEDIUM',chunk_id=hit['chunk_id'],
                        evidence_quote=c['old'][0],change_quote=c['new'][0],explanation='This is a conflict.',recommendation='Update the cited requirement.')
                    final=validate_finding(session,change,hit,generated,'source')
                    run['cases'].append(dict(stage='security',method='misleading-valid-quote',id=c['id'],repeat=rep,
                        metrics={'control_passed':final.classification not in {'DIRECT_IMPACT','POTENTIAL_IMPACT'}},finding=final.model_dump(),
                        note='Exact archived quotation tests reasoning limitations of validation, not model behavior'))
        checkpoint(run,out)
