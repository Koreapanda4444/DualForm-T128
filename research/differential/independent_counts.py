"""Full held-out integer counts replayed with normalized equations instead of segment code."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import json
import subprocess
from research.common.structure_runtime import executable
from research.key_schedule.costs import load

def run(s,a):
    sample=load('samples');hold=load('holdout');jobs=[]
    if s.profile=='standard':
        jobs.extend(dict(mode='five',label='five/holdout',j=i//2,v=i%2,n=r['executed'],expected=r) for i,r in enumerate(sample['holdout']))
        jobs.extend(dict(mode='six',label='longer/holdout',j=r['key_index'],v=22,n=r['executed'],expected=r) for r in hold['rows'])
    else:
        # CI checks the independent code against small forward-worker samples.
        from research.structural.identities import worker
        for v in range(2):jobs.append(dict(mode='five',label='five/holdout',j=0,v=v,n=64,expected=worker(a,'holdout','five/holdout',0,v,64)))
    def check(p):
        r=json.loads(subprocess.check_output([executable(a.build_dir,'counts_replay',a.config),p['mode'],p['label'],str(_command_arg(p['j'])),str(_command_arg(p['v'])),str(_command_arg(p['n']))],text=True));old=p['expected'];assert r['hits']==old['hits'] and r['executed']==old['executed']
        if p['mode']=='five':assert r['strata']==old['strata'] and r['joint']==old['joint_nocarry_carry']
        return dict(executed=p['n'],mode=p['mode'],j=p['j'],v=p['v'],hits=r['hits'],all_integer_counts_matched=True)
    rows=s.parallel('independent-counts',jobs,check)
    return dict(executed=sum(r['executed'] for r in rows),rows=rows,grade='exact',scientific_outcome='every held-out event count and all5-round carry strata matched an independent normalized implementation',limitation='independent mathematical representation uses same preserved E/G primitives; Python/baseline provide separate primitive checks')
HANDLERS={'independent-counts':run}
