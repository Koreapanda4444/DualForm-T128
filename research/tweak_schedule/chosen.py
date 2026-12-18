
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import json
import math
from research.common.exact_runtime import sha, write_json
from research.differential.observations import worker
from research.differential.screening import rank_key
from research.differential.validation import evaluate
ROUNDS=[2,3,4,6,8,12,24]

def run(s,a):
    keys=1 if s.profile=='smoke' else 8;n=32 if s.profile=='smoke' else 16384
    params=[dict(partition='chosen-discovery',j=j,delta_index=v,n=n,rounds=ROUNDS) for j in range(keys) for v in range(4)]
    rows=s.parallel('chosen-tweak',params,lambda p:dict(j=p['j'],delta_index=p['delta_index'],**worker(a,'chosen','chosen/discovery',p['j'],p['delta_index'],n,0,ROUNDS,0,0)))
    eligible=[]
    if s.profile!='smoke':
        lookup={(r['j'],r['delta_index']):r for r in rows}
        for v in range(4):
            for ri,q in enumerate(ROUNDS):
                for bit in range(128):
                    k=[lookup[j,v]['raw_counts'][ri*128+bit] for j in range(keys)]
                    z=[2*math.sqrt(n)*abs(count/n-.5) for count in k]
                    if min(z)<2:continue
                    rec=dict(kind='chosen-tweak',q=q,round_start=0,delta_index=v,output_bit=bit,oracle='fixed-key chosen-tweak CPA',direction='absolute ranking; preserve per-key signs')
                    eligible.append(dict(record=rec,score=min(z),mean_z=sum(z)/keys,by_key=[dict(j=j,k=count,n=n,z=z[j],effect=count/n-.5) for j,count in enumerate(k)]))
    selected=sorted(eligible,key=rank_key)[:2]
    frozen=dict(candidates=selected,rule='same min-key z>=2 and preregistered score/mean/round/lex ordering; max2; related-tweak model separate from fixed-tweak discovery')
    frozen['selection_hash']=sha(frozen);write_json(s.out/'chosen-candidates.json',frozen)
    validation=evaluate(s,a,selected,'validation',8,65536,max(1,len(selected)*8),frozen['selection_hash'],chosen=True)
    finalists=sorted([r for r in validation if r['score']>=2],key=rank_key)[:2]
    holdout_def=dict(candidates=[r['record'] for r in finalists],source_hash=frozen['selection_hash']);holdout_def['selection_hash']=sha(holdout_def)
    write_json(s.out/'chosen-holdout.json',holdout_def)
    holdout=evaluate(s,a,finalists,'holdout',16,262144,max(1,len(finalists)*16),holdout_def['selection_hash'],chosen=True)
    return dict(executed=keys*4*n,generated_pairs=keys*4*n,pair_round_observations=keys*4*n*len(ROUNDS),
        cells=keys*4*len(ROUNDS)*128,round_counts=ROUNDS,generator_q=0,rows=rows,selection=frozen,validation=validation,holdout=holdout,
        actual_tweak_contexts_created=keys*4*n*2,actual_schedule_shake_calls=keys*4+keys*4*n*14,
        duplicate_or_reversed_pairs=sum(r['duplicate_or_reversed_pairs'] for r in rows),
        outcome='registered actual-SHAKE chosen-tweak screening; zero candidates is valid',
        limitation='different-tweak ideal null uses independent permutations; no master-key recovery or proof against smaller/other effects')
HANDLERS={'chosen-tweak':run}
