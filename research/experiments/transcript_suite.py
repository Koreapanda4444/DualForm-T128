
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, source_dir as _source_dir, module_name as _module_name
import argparse
import importlib
import json
from pathlib import Path
import signal
import time
from research.common.checkpoints import Session, BudgetExhausted
from research.common.exact_runtime import ROOT, sample2, write_json

def input_contract(s,a):
    def compute():
        n=8 if s.profile=='smoke' else 1024
        vals=[sample2('input-contract/discovery',j,0,0,16).hex() for j in range(n)]
        assert vals==[sample2('input-contract/discovery',j,0,0,16).hex() for j in range(n)]
        assert vals[0]!=sample2('input-contract/holdout',0,0,0,16).hex()
        return dict(executed=n,fixtures=vals[:2],outcome='deterministic input and partition separation checked')
    return s.task('input-contract',dict(partition='discovery',n=8 if s.profile=='smoke' else 1024),compute)
HANDLERS={'input-contract':input_contract}
# Modules register implemented experiments; absent modules are not executed as successful stubs.
for module in ('components','carry','recovery','observations','models','peeling','solver_search','screening','validation','chosen','higher_order'):
    p=(_source_dir(__file__) / (module + '.py'))
    if _relocate(p).exists():HANDLERS.update(importlib.import_module(_module_name(module, 'research/phase2')).HANDLERS)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--config',default='Release')
    p.add_argument('--profile',choices=['smoke','standard'],default='standard');p.add_argument('--budget-seconds',type=float)
    p.add_argument('--output',type=Path);p.add_argument('--resume',type=Path);p.add_argument('--only',nargs='+',choices=list(HANDLERS))
    p.add_argument('--workers',type=int,default=min(4,__import__('os').cpu_count() or 1))
    p.add_argument('--candidate-file',type=Path)
    a=p.parse_args();out=a.resume or a.output
    if out is None:p.error('--output or --resume required')
    if a.resume:
        a.profile=json.loads(_relocate(out / 'checkpoint.json').read_text())['binding']['profile']
    budget=a.budget_seconds if a.budget_seconds is not None else (120 if a.profile=='smoke' else 7200)
    if budget<0 or not 1<=a.workers<=4:p.error('invalid budget or workers')
    s=Session(out,a.profile,budget,bool(a.resume),a.workers)
    def stop(*_):s.stop=True
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    doc=dict(schema_version=1,binding=s.bind,execution_status='incomplete',implemented=list(HANDLERS),selected=a.only or list(HANDLERS),experiments={})
    try:
        for name in doc['selected']:
            print('running '+name,flush=True)
            doc['experiments'][name]=HANDLERS[name](s,a);s.save();write_json(out/'summary.json',doc)
        blocked=[name for name,value in doc['experiments'].items() if value.get('execution_status')=='blocked_dependency']
        doc['blocked_experiments']=blocked
        doc['execution_status']='incomplete' if blocked else 'completed'
        doc['command_status']='completed'
    except BudgetExhausted:doc['limitation']='wall-clock budget or requested interruption; completed chunks retained'
    except Exception as e:
        doc['execution_status']='error';doc['error']=f'{type(e).__name__}: {e}';raise
    finally:
        s.save();doc['elapsed_seconds']=s.checkpoint['elapsed_seconds'];write_json(out/'summary.json',doc)
    print(doc['execution_status'],out,flush=True)
    return 1 if doc['execution_status']=='error' else 0
if __name__=='__main__':raise SystemExit(main())
