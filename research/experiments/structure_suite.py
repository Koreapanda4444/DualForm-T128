"""Registered finite experiments, using the Phase2 checkpoint implementation."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, source_dir as _source_dir, module_name as _module_name, command_arg as _command_arg
import argparse
import importlib
import json
from pathlib import Path
import signal
import subprocess
import sys
from research.common.structure_runtime import session, BudgetExhausted, write_json, environment
from tests.research.checkpoint_contract import check
HANDLERS={'contract':lambda s,a:s.task('contract',{'partition':'deterministic'},check)}
for name in ('identities','dependencies','probability','samples','diffusion','propagation','bounds','longer','holdout','parity_bound','reduced_recovery','reduced_search','schedule','cubes','independent_counts'):
    if _relocate((_source_dir(__file__) / (name + '.py'))).exists():HANDLERS.update(importlib.import_module(_module_name(name, 'research/phase3')).HANDLERS)
def main():
    p=argparse.ArgumentParser();p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--config',default='Release');p.add_argument('--profile',choices=['smoke','standard'],default='standard');p.add_argument('--budget-seconds',type=float);p.add_argument('--output',type=Path);p.add_argument('--resume',type=Path);p.add_argument('--only',nargs='+',choices=list(HANDLERS));p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    out=a.resume or a.output
    if not out:p.error('--output or --resume required')
    if a.resume:a.profile=json.loads(_relocate(out / 'checkpoint.json').read_text())['binding']['profile']
    budget=a.budget_seconds if a.budget_seconds is not None else (180 if a.profile=='smoke' else 14400)
    if budget<0 or not 1<=a.workers<=4:p.error('invalid budget/workers')
    s=session(out,a.profile,budget,bool(a.resume),a.workers)
    def stop(*_):s.stop=True
    signal.signal(signal.SIGINT,stop);signal.signal(signal.SIGTERM,stop)
    try:dirty=bool(subprocess.check_output(['git','status','--porcelain'],text=True));git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    except (OSError,subprocess.CalledProcessError):dirty=None;git='source-archive'
    doc=dict(schema_version=1,command=' '.join([sys.executable,*sys.argv]),source_commit_at_execution=git,working_tree_at_execution='dirty; exact source hashes in chunks/binding' if dirty else 'clean' if dirty is False else 'source archive',binding=s.bind,environment=environment(),execution_status='incomplete',scientific_outcome='per experiment',selected=a.only or list(HANDLERS),experiments={})
    try:
        for name in doc['selected']:
            print('running',name,flush=True);doc['experiments'][name]=HANDLERS[name](s,a);s.save();write_json(out/'summary.json',doc)
        doc['execution_status']='completed'
    except BudgetExhausted:doc['limitation']='wall budget/interruption; completed chunks retained'
    except Exception as e:doc['execution_status']='error';doc['error']=str(_command_arg(e));raise
    finally:s.save();doc['elapsed_seconds']=s.checkpoint['elapsed_seconds'];doc['completed_chunks']=len(s.checkpoint['completed_chunks']);write_json(out/'summary.json',doc)
    print(doc['execution_status'],out,flush=True)
    return 0 if doc['execution_status']=='completed' else 1
if __name__=='__main__':raise SystemExit(main())
