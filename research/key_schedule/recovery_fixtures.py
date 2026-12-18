
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import inspect
import json
import time
from research.common.exact_runtime import sample2, c_oracle, ref, sha
from research.key_schedule.transcript_recovery import chosen_plaintexts, recover3, NoCandidate

def one_batch(build,config,start,end):
    start_time=time.monotonic();cases=[];fixtures=[]
    for j in range(start,end):
        k=sample2('recovery3/fixed-key',j,0,0,32);t=sample2('recovery3/fixed-tweak',j,0,0,16)
        ps=chosen_plaintexts()+[sample2('recovery3/verification',j,3,i,16) for i in range(4)]
        cases.extend((k,t,p) for p in ps);fixtures.append((k,t,ps))
    rows=c_oracle(build,cases,config);comparisons=[];witness=None
    for offset,(k,t,ps) in enumerate(fixtures):
        rr=rows[20*offset:20*(offset+1)]
        external=tuple((p,bytes.fromhex(r['trace'][3])) for p,r in zip(ps[:16],rr[:16]))
        recovered,cost=recover3(external)
        expected=tuple(int(x,16) for x in rr[0]['sk'][:3]);assert recovered==expected
        assert ref.schedule(k,t)[:3]==recovered
        for i in range(20):assert ref.encrypt(recovered,ps[i],3).hex()==rr[i]['trace'][3]
        comparisons.append(cost['sbox_comparisons'])
        if witness is None:
            witness=dict(fixture_index=start+offset,transcript=[dict(plain=p.hex(),cipher=c.hex()) for p,c in external],
                recovered_subkeys=[f'{x:016x}' for x in recovered],verification=[dict(plain=ps[i].hex(),cipher=rr[i]['trace'][3]) for i in range(16,20)])
    return dict(executed=end-start,oracle_queries=16*(end-start),verification_queries=4*(end-start),failures=0,
        sbox_comparisons=comparisons,witness=witness,elapsed_seconds=time.monotonic()-start_time,outcome='SK0-SK2 recovered solely from fixed-tweak CPA transcript')

def run(s,a):
    n=2 if s.profile=='smoke' else 1024
    rows=[]
    # Batches bound transcript memory; each completed batch is immutable and resumable.
    for start in range(0,n,16):
        end=min(n,start+16)
        rows.append(s.task('recovery3',dict(partition='attack+verification',n=end-start,start=start,end=end,rounds=3),lambda start=start,end=end:one_batch(a.build_dir,a.config,start,end)))
    costs=[v for r in rows for v in r['sbox_comparisons']]
    return dict(executed=n,oracle_queries=16*n,verification_queries=4*n,failures=sum(r['failures'] for r in rows),
        round_start=0,round_count=3,attack_model='nonadaptive chosen plaintext; fixed key/tweak',schedule_model='actual SHAKE',
        recovered='SK0,SK1,SK2 only',sbox_comparisons=dict(min=min(costs),max=max(costs),sum=sum(costs)),
        elapsed_seconds=sum(r['elapsed_seconds'] for r in rows),witness=rows[0]['witness'],
        attack_input_fields=['plaintext','ciphertext'],independent_replay_status='C oracle and Python formula matched on training and 4 new plaintexts per key',
        limitation='not master-key or remaining-round recovery')
HANDLERS={'recovery3':run}
