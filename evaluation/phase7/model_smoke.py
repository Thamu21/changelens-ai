"""Local, synthetic Qwen compatibility smoke check with unchanged generation options."""
import json
import subprocess
import threading
import time
from pathlib import Path

from .common import ROOT, resources
from app.core.config import Settings
from app.intelligence.ollama import OllamaClient, SYSTEM
from app.schemas.impact import ModelFinding

MODEL = 'qwen3:4b-instruct-2507-q4_K_M'


def main():
    settings = Settings(_env_file=None, ollama_model=MODEL)
    client = OllamaClient(settings)
    model = client.preflight()  # Original model-size, RAM, VRAM and single-loaded-model guards.
    data = {'old_text':'The gateway shall limit uploads to 8 MB.',
            'new_text':'The gateway shall limit uploads to 16 MB.',
            'candidate':{'chunk_id':'synthetic-smoke-chunk','text':'The gateway shall limit uploads to 8 MB.'}}
    payload = {'model':MODEL,'messages':[{'role':'system','content':SYSTEM},
              {'role':'user','content':json.dumps(data,ensure_ascii=False)}],
              'format':ModelFinding.model_json_schema(),'stream':False,'keep_alive':0,
              'options':{'temperature':0,'seed':42,'num_ctx':4096,'num_predict':384,'num_gpu':model['num_gpu']}}
    samples=[]
    stop=threading.Event()
    def sample():
        while not stop.is_set():
            try:
                result=subprocess.run(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],
                                      capture_output=True,text=True,timeout=5,check=True)
                used=int(result.stdout.strip().splitlines()[0])
                loaded=client.request('GET','/api/ps').get('models',[])
                samples.append({'gpu_used_mib':used,'loaded':[{'name':x.get('name'),'size_vram':x.get('size_vram')}
                                                            for x in loaded]})
            except Exception as exc:
                samples.append({'sample_error':type(exc).__name__})
            stop.wait(0.25)
    before=resources(); monitor=threading.Thread(target=sample,daemon=True); monitor.start()
    tick=time.perf_counter()
    try:
        response=client.request('POST','/api/chat',payload,settings.ollama_timeout_seconds)
    finally:
        duration=time.perf_counter()-tick; stop.set(); monitor.join(timeout=6)
    after=resources()
    message=response.get('message',{})
    finding=ModelFinding.model_validate_json(message['content'])
    summary={'model':model,'request_options':payload['options'],'done':response.get('done'),
             'done_reason':response.get('done_reason'),'message_keys':list(message),
             'thinking_present':bool(message.get('thinking')) or '<think>' in message.get('content',''),
             'thinking_chars':len(message.get('thinking','')),
             'schema_valid':True,'finding':finding.model_dump(),
             'wall_seconds':duration,
             'ollama_durations_ns':{k:response.get(k) for k in ('total_duration','load_duration','eval_duration')},
             'token_counts':{k:response.get(k) for k in ('prompt_eval_count','eval_count')},
             'resource_before':before,'resource_after':after,
             'gpu_used_sample_peak_mib':max((x['gpu_used_mib'] for x in samples if 'gpu_used_mib' in x),default=None),
             'loaded_model_samples':[x for x in samples if x.get('loaded')],
             'raw_response':response}
    out=ROOT/'.cache/verification/qwen3-model-smoke.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    print(out)
    print(json.dumps({k:v for k,v in summary.items() if k not in ('raw_response','finding','loaded_model_samples')},indent=2))


if __name__=='__main__': main()
