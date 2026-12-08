"""Development-only trace diagnostics for the preserved matched model results."""
import csv
import json
from collections import Counter
from pathlib import Path

from .common import ROOT


def raw_class(event):
    try: return json.loads(event['response']['message']['content']).get('classification')
    except (ValueError,KeyError,TypeError,AttributeError): return 'invalid_json'


def main():
    out=ROOT/'evaluation/results/phase7-model-comparison'
    summary=json.loads((out/'summary.json').read_text(encoding='utf-8'))
    cases={}
    report={'models':{},'case_changes':{}}
    for name,cfg in summary['configurations'].items():
        rows=[]; rejections=Counter(); raw_classes=Counter(); fallbacks=Counter(); thinking=0
        retrieval_empty=[]; injection_screen=[]; gpu_modes=Counter(); preflight_ram=[]
        for source in cfg['sources']:
            run=json.loads((ROOT/source['path']).read_text(encoding='utf-8'))
            for case in run['cases']:
                events=[json.loads(line) for line in Path(case['evaluation_trace']['path']).read_text(encoding='utf-8').splitlines()]
                retrieved=[event for event in events if event['event']=='retrieval']
                if retrieved and all(not event.get('hits') for event in retrieved): retrieval_empty.append(case['id'])
                if any('Instruction-like candidate passage excluded' in ' '.join(finding.get('limitations',[]))
                       for finding in case['report']['findings']):
                    injection_screen.append(case['id'])
                for event in events:
                    if event['event']=='validator_rejection': rejections[event.get('code','unknown')]+=1
                    if event['event']=='application_fallback': fallbacks[event.get('code','unknown')]+=1
                    if event['event']=='raw_llm_response':
                        message=event['response'].get('message',{})
                        thinking+=bool(message.get('thinking') or '<think>' in message.get('content',''))
                        try: raw_classes[json.loads(message['content']).get('classification','missing')]+=1
                        except (ValueError,KeyError,TypeError): raw_classes['invalid_json']+=1
                info=case['report']['model_information']
                if info.get('used'):
                    gpu_modes[str(info.get('num_gpu'))]+=1
                    preflight_ram.append(info.get('hardware',{}).get('available_ram_gib'))
                rows.append({'id':case['id'],'predicted':case['predicted'],'raw_classes':[
                    raw_class(event) for event in events if event['event']=='raw_llm_response'],
                    'rejection_codes':[event.get('code') for event in events if event['event']=='validator_rejection'],
                    'fallback_codes':[event.get('code') for event in events if event['event']=='application_fallback']})
        cases[name]={row['id']:row for row in rows}
        report['models'][name]={'rejection_codes':dict(rejections),'raw_classifications':dict(raw_classes),
            'fallback_codes':dict(fallbacks),'thinking_responses':thinking,
            'retrieval_empty_cases':retrieval_empty,'injection_screen_cases':injection_screen,
            'gpu_num_gpu_counts':dict(gpu_modes),'minimum_preflight_ram_gib':min(x for x in preflight_ram if x is not None)}
    with (out/'cases.csv').open(encoding='utf-8',newline='') as file:
        detail=list(csv.DictReader(file))
    by_name={name:{row['id']:row for row in detail if row['config']==name} for name in cases}
    changes=[]
    for case_id in sorted(cases['llama']):
        old,new=cases['llama'][case_id],cases['qwen'][case_id]
        labels=by_name['llama'][case_id]
        row={'id':case_id,'agent_label':labels['authored_impact'],'r1_label':labels['r1_impact'],
             'llama':old['predicted'],'qwen':new['predicted'],
             'llama_raw':old['raw_classes'],'qwen_raw':new['raw_classes'],
             'llama_rejections':old['rejection_codes'],'qwen_rejections':new['rejection_codes']}
        for stream,key in [('agent','agent_label'),('r1','r1_label')]:
            before=old['predicted']==row[key]; after=new['predicted']==row[key]
            row[stream+'_outcome']='improved' if after and not before else 'regressed' if before and not after else 'unchanged_correct' if before else 'unchanged_wrong'
        changes.append(row)
    report['case_changes']={'improved_agent':[r['id'] for r in changes if r['agent_outcome']=='improved'],
        'regressed_agent':[r['id'] for r in changes if r['agent_outcome']=='regressed'],
        'improved_r1':[r['id'] for r in changes if r['r1_outcome']=='improved'],
        'regressed_r1':[r['id'] for r in changes if r['r1_outcome']=='regressed'],
        'changed_predictions':[r['id'] for r in changes if r['llama']!=r['qwen']]}
    for name in ('llama','qwen'):
        sample=ROOT/f'.cache/verification/model-{name}-gpu-samples.csv'
        with sample.open(encoding='utf-8',newline='') as file:
            values=[int(row['used_mib']) for row in csv.DictReader(file)]
        report['models'][name]['gpu_sample_count']=len(values)
        report['models'][name]['gpu_used_mib_min']=min(values)
        report['models'][name]['gpu_used_mib_max']=max(values)
    (out/'diagnostics.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    with (out/'case_changes.csv').open('w',encoding='utf-8',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=changes[0]);writer.writeheader()
        for row in changes: writer.writerow({k:json.dumps(v) if isinstance(v,list) else v for k,v in row.items()})
    print(out/'diagnostics.json')


if __name__=='__main__': main()
