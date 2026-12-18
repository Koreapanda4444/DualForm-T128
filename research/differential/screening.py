
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import json
import math
from research.differential.observations import worker
from research.common.exact_runtime import sha, write_json
ROUNDS=[3,4,5,6,8,12,24]

def record(kind,q,ibit,obit):
    return dict(kind=kind,q=q,round_start=0,input_bit=ibit,output_bit=obit,oracle='fixed-key fixed-tweak CPA',direction='absolute effect for ranking; signed per-key counts retained')

def rank_key(x):return (-x['score'],-x['mean_z'],-x['record']['q'],json.dumps(x['record'],sort_keys=True,separators=(',',':')))

def select(rows,kind,keys,n):
    eligible=[]
    width=128 if kind=='differential' else 1024
    dims=range(128) if kind=='differential' else [0]
    lookup={(r['j'],r.get('dimension',0)):r for r in rows}
    for dim in dims:
        if (0,dim) not in lookup:continue
        for ri,q in enumerate(ROUNDS):
            for cell in range(width):
                counts=[lookup[j,dim]['raw_counts'][ri*width+cell] for j in range(keys)]
                z=[2*math.sqrt(n)*abs(k/n-.5) for k in counts]
                if q<5 or min(z)<2:continue
                ib,ob=(dim,cell) if kind=='differential' else (4*(cell//32),4*(cell%32))
                r=record(kind,q,ib,ob);eligible.append(dict(record=r,score=min(z),mean_z=sum(z)/keys,by_key=[dict(j=j,k=k,n=n,z=z[j],effect=k/n-.5) for j,k in enumerate(counts)]))
    return sorted(eligible,key=rank_key)

def run(s,a):
    keys=1 if s.profile=='smoke' else 4;nd=32 if s.profile=='smoke' else 4096;nl=64 if s.profile=='smoke' else 65536
    dims=[31,35] if s.profile=='smoke' else list(range(128))
    params=[dict(partition='discovery',j=j,dimension=d,n=nd,rounds=ROUNDS) for j in range(keys) for d in dims]
    diff=s.parallel('differential',params,lambda p:dict(j=p['j'],dimension=p['dimension'],**worker(a,'diff','differential/discovery',p['j'],p['dimension'],nd,0,ROUNDS,p['dimension'],0)))
    params=[dict(partition='discovery',j=j,n=nl,rounds=ROUNDS) for j in range(keys)]
    linear=s.parallel('linear',params,lambda p:dict(j=p['j'],**worker(a,'linear','linear/discovery',p['j'],0,nl,0,ROUNDS,0,0)))
    # A smoke run validates workers, not a reduced substitute for registered discovery.
    candidates=[] if s.profile=='smoke' else sorted(select(diff,'differential',keys,nd)+select(linear,'linear',keys,nl),key=rank_key)[:4]
    frozen=dict(candidates=candidates,rule='min-key z>=2; then score, mean-z, longer-q, record lexicographic; new slots q>=5; at most4',discovery_only=True)
    frozen['selection_hash']=sha(frozen);write_json(s.out/'frozen-candidates.json',frozen)
    return dict(round_counts=ROUNDS,generator_q=0,differential_column_order='output bits0..127',linear_column_order='input mask0,4,...124 outer; output mask0,4,...124 inner; zero parity counts',family_sizes={'differential':458752,'linear':28672},executed=keys*len(dims)*nd,generated_differential_pairs=keys*len(dims)*nd,
        differential_pair_round_observations=keys*len(dims)*nd*len(ROUNDS),differential_cells=keys*len(dims)*len(ROUNDS)*128,
        linear_plaintexts=keys*nl,linear_prefixes=keys*nl*len(ROUNDS),linear_cells=keys*len(ROUNDS)*1024,
        differential_rows=diff,linear_rows=linear,selection=frozen,
        duplicate_or_reversed_pairs=sum(r['duplicate_or_reversed_pairs'] for r in diff),
        limitation='discovery selection is not confirmation; q3/q4 are controls; independent validation/holdout required')
HANDLERS={'screening':run}
