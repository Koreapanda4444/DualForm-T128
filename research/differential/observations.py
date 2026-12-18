
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import json
import subprocess
from research.common.exact_runtime import executable, sample2, ref, bound
ROUNDS=[2,3,4,5,6,7,8,10,12,16,20,24]

def worker(a,kind,label,j,v,n,offset,rounds,ibit,obit):
    args=[executable(a.build_dir,'differential_worker',a.config),kind,label,str(_command_arg(j)),str(_command_arg(v)),str(_command_arg(n)),str(_command_arg(offset)),str(_command_arg(sum(1<<q for q in rounds))),str(_command_arg(ibit)),str(_command_arg(obit))]
    return json.loads(subprocess.check_output(args,text=True))

def roundwise(s,a):
    n=64 if s.profile=='smoke' else 65536;keys=1 if s.profile=='smoke' else 16
    params=[dict(partition='observation',j=j,n=n,rounds=ROUNDS) for j in range(keys)]
    rows=s.parallel('roundwise',params,lambda p:dict(j=p['j'],**worker(a,'roundwise','roundwise/observation',p['j'],0,n,0,ROUNDS,31,1)))
    assert all(r['identity_mismatches']==0 for r in rows)
    for row in rows:row['effects']=[dict(q=q,k=k,n=n,**bound(k,n,192)) for q,k in zip(ROUNDS,row['raw_counts'])]
    return dict(executed=keys*n,generated_pairs=keys*n,pair_round_observations=keys*n*len(ROUNDS),statistical_cells=keys*len(ROUNDS),
        round_start=0,round_counts=ROUNDS,rounds_share_plaintexts=True,generator_q=0,rows=rows,
        exact_q4_probability='32751/32768',outcome='finite-sample counts; no p-value gate; 3r R bit1 equals 4r L bit1',
        duplicate_or_reversed_pairs=sum(r['duplicate_or_reversed_pairs'] for r in rows))
HANDLERS={'roundwise':roundwise}
