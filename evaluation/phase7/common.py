import csv
import ctypes
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'backend'))
sys.path.insert(0,str(ROOT/'scripts'))

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def load_dataset(split):
    path=ROOT/f'evaluation/datasets/phase7_{split}.json'
    data=json.loads(path.read_text(encoding='utf-8'))
    from .metrics import IMPACT_CLASSES
    ids=[c['id'] for c in data['cases']]
    if len(set(ids))!=len(ids) or data['split']!=split: raise ValueError('Invalid dataset IDs/split')
    for c in data['cases']:
        if c['impact'] not in IMPACT_CLASSES or not set(c['relevant'])<=set(ids): raise ValueError('Invalid labels')
        if any(s not in c['candidate'] for s in c['evidence_spans']): raise ValueError('Gold evidence absent')
        for event in c['events']:
            if event['old'] and event['old'] not in c['old']: raise ValueError('Gold old passage absent')
            if event['new'] and event['new'] not in c['new']: raise ValueError('Gold new passage absent')
    return data

def passages(texts):
    return [{'identifier':f'p{i}','original_text':t,'section_heading':None,'page_number':None} for i,t in enumerate(texts)]

def resources():
    result={}
    try:
        from check_resources import resources as read
        disk,ram=read(); result.update(disk_free_gib=disk,available_ram_gib=ram)
        class Counters(ctypes.Structure):
            _fields_=[('cb',ctypes.c_ulong),('faults',ctypes.c_ulong)]+[(k,ctypes.c_size_t) for k in ('peak_ws','ws','peak_paged','paged','peak_nonpaged','nonpaged','pagefile','peak_pagefile','private')]
        c=Counters(); c.cb=ctypes.sizeof(c)
        handle=ctypes.windll.kernel32.GetCurrentProcess
        handle.restype=ctypes.c_void_p
        get=ctypes.windll.psapi.GetProcessMemoryInfo
        get.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_ulong]
        if get(handle(),ctypes.byref(c),c.cb): result.update(process_rss_mib=c.ws/2**20,process_lifetime_peak_rss_mib=c.peak_ws/2**20)
    except Exception as e: result['ram_measurement_error']=str(e)
    try:
        r=subprocess.run(['nvidia-smi','--query-gpu=name,memory.used,memory.total','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=5,check=True)
        result['gpu_snapshot']=r.stdout.strip()
    except Exception as e: result['gpu_measurement_error']=str(e)
    return result

def metadata(args):
    paths=[ROOT/'evaluation/PROTOCOL.md',ROOT/f'evaluation/datasets/phase7_{args.split}.json']
    paths+=list((ROOT/'backend').glob('*.lock'))+list((ROOT/'backend').glob('*.lock.json'))
    paths+=list((ROOT/'evaluation/phase7').glob('*.py'))+list((ROOT/'backend/app').rglob('*.py'))
    versions={}
    for name in ('torch','sentence-transformers','chromadb','transformers','pydantic'):
        try: versions[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError: versions[name]=None
    return {'created_utc':datetime.now(timezone.utc).isoformat(),'platform':platform.platform(),'python':sys.version,
        'processor':platform.processor(),'packages':versions,'arguments':vars(args),
        'sha256':{str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in sorted(paths)},
        'resource_start':resources(),'label_status':'Agent-authored, independent of predictions; human adjudication pending'}

def save(run,path):
    path.mkdir(parents=True,exist_ok=True)
    temp=path/'results.tmp'; temp.write_text(json.dumps(run,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8'); temp.replace(path/'results.json')
    fields=['stage','id','repeat','method','seconds','error','metrics','gold','predicted']
    with (path/'cases.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for row in run['cases']:
            w.writerow({k:json.dumps(row[k],ensure_ascii=False) if isinstance(row.get(k),(list,dict)) else row.get(k) for k in fields})
    with (path/'human_review.csv').open('w',encoding='utf-8',newline='') as f:
        fields=['run','case','repeat','reviewer','evidence_relevance_0_2','faithfulness_0_2','recommendation_0_2','unsupported_prose_yes_no_uncertain','severity_agrees','rationale']
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for row in run['cases']:
            if row['stage'] in {'impact','pipeline'}: w.writerow({'run':path.name,'case':row['id'],'repeat':row['repeat']})
