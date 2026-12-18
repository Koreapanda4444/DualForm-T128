
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
import concurrent.futures
import json
import os
from pathlib import Path
import time
from research.common.exact_runtime import binding, sha, write_json, ROOT, CORE_FILES
import hashlib
import subprocess

class BudgetExhausted(Exception):pass

class Session:
    def __init__(self,out,profile,budget,resume=False,workers=None,*,binding_override=None,context=None):
        self.out=Path(out);_relocate(self.out).mkdir(parents=True, exist_ok=True)
        self.profile=profile;self.budget=budget;self.start=time.monotonic();self.workers=workers or min(4,os.cpu_count() or 1)
        self.bind=binding_override if binding_override is not None else binding(profile);self.context=context or {};self.stop=False
        p=self.out/'checkpoint.json'
        if resume:
            self.checkpoint=json.loads(_relocate(p).read_text());assert self.checkpoint['binding']==self.bind,'checkpoint binding mismatch'
        else:
            if _relocate(p).exists():raise ValueError('checkpoint already exists; use --resume or a new output directory')
            self.checkpoint=dict(schema_version=1,binding=self.bind,completed_chunks={},elapsed_seconds=0)
        self.prior=self.checkpoint['elapsed_seconds'];self.save()
    def remaining(self):return max(0,self.budget-self.prior-(time.monotonic()-self.start))
    def save(self):
        self.checkpoint['elapsed_seconds']=self.prior+(time.monotonic()-self.start) if hasattr(self,'prior') else 0
        write_json(self.out/'checkpoint.json',self.checkpoint)
    def identity(self,experiment,parameters):return sha(dict(experiment=experiment,parameters=parameters,binding=self.bind))
    def cached(self,tid):
        row=self.checkpoint['completed_chunks'].get(tid)
        if row is None:return None
        p=self.out/row['path'];assert hashlib.sha256(_relocate(p).read_bytes()).hexdigest()==row['sha256'],'chunk changed'
        return json.loads(_relocate(p).read_text())['data']
    def commit(self,tid,experiment,params,data,elapsed):
        assert tid not in self.checkpoint['completed_chunks'],'duplicate committed chunk'
        if isinstance(params.get('n'),int) and isinstance(data.get('executed'),int):assert data['executed']==params['n'],'partial chunk cannot be committed as completed'
        git=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if _relocate(ROOT / '.git').exists() else 'archive-checkout'
        p=self.out/'chunks'/(tid+'.json')
        model='non-oracle mathematical/model analysis' if experiment in ('components','carry','models','input-contract') else 'chosen-tweak CPA' if experiment.startswith('chosen') else 'fixed-key fixed-tweak CPA'
        schedule=data.get('schedule_model','component-only; no schedule hypothesis' if experiment in ('components','carry','input-contract') else 'actual SHAKE oracle; model details in data' if experiment in ('models','solver','peeling') else 'actual SHAKE prefix')
        record=dict(schema_version=1, experiment_id=experiment, experiment_definition_hash=sha(params), git_commit=git, source_hashes={str(_command_arg(x.relative_to(ROOT))): hashlib.sha256(_relocate(x).read_bytes()).hexdigest() for x in CORE_FILES}, research_source_hashes={str(_command_arg(x.relative_to(ROOT))).replace('\\', '/'): hashlib.sha256(_relocate(x).read_bytes()).hexdigest() for x in _glob_paths(ROOT / self.context.get('source_dir', 'research/phase2'), '*', recursive=False) if _relocate(x).is_file()}, spec_hash=self.bind['spec_hash'], attack_model=model, schedule_model=schedule, round_start=0, round_count=params.get('rounds') if isinstance(params.get('rounds'), int) else None, round_counts=params.get('rounds') if isinstance(params.get('rounds'), list) else None, input_rule=self.bind['input_rule'], dataset_partition=params.get('partition', 'deterministic'), requested=params.get('n'), executed=data.get('executed'), completed_chunks=[tid], oracle_queries=data.get('oracle_queries', 0), verification_queries=data.get('verification_queries', 0), memory_usage='bounded workers; process measurements recorded by experiment when available', elapsed_seconds=elapsed, budget_seconds=self.budget, execution_status='completed', scientific_outcome=data.get('scientific_outcome', data.get('outcome', 'measured')), limitation=data.get('limitation'), data=data)
        record.update(self.context.get('record',{}))
        record.update(data.get('record_metadata',{}))
        if self.context:record['parameters']=params
        write_json(p,record)
        self.checkpoint['completed_chunks'][tid]=dict(path=str(_command_arg(p.relative_to(self.out))), sha256=hashlib.sha256(_relocate(p).read_bytes()).hexdigest())
        self.save()
    def task(self,experiment,params,fn):
        tid=self.identity(experiment,params);old=self.cached(tid)
        if old is not None:return old
        if self.stop or not self.remaining():raise BudgetExhausted()
        start=time.monotonic();data=fn()
        self.commit(tid,experiment,params,data,time.monotonic()-start);return data
    def parallel(self,experiment,parameters,fn):
        rows={};pending=[]
        for i,p in enumerate(parameters):
            tid=self.identity(experiment,p);old=self.cached(tid)
            if old is not None:rows[i]=old
            else:pending.append((i,tid,p))
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.workers) as pool:
            active={};it=iter(pending)
            while True:
                while len(active)<self.workers and self.remaining() and not self.stop:
                    job=next(it,None)
                    if job is None:break
                    i,tid,p=job;start=time.monotonic();active[pool.submit(fn,p)]=(i,tid,p,start)
                if not active:break
                done,_=concurrent.futures.wait(active,return_when=concurrent.futures.FIRST_COMPLETED)
                for future in done:
                    i,tid,p,start=active.pop(future);data=future.result()
                    self.commit(tid,experiment,p,data,time.monotonic()-start);rows[i]=data
        if len(rows)!=len(parameters):raise BudgetExhausted()
        return [rows[i] for i in range(len(parameters))]
