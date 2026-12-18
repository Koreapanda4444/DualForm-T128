"""Three external CPA pairs recover SK0..2; verifier keys never enter the attack."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import json
import struct
import time
import tracemalloc
from research.common.structure_runtime import ref, inverse_linear, inverse_even, inverse_odd, c_oracle, sample3
from research.key_schedule.signatures import Q, signature
from research.key_schedule.transcript_recovery import recover3 as legacy_recover3, chosen_plaintexts, NoCandidate
LOOKUP={signature(h,Q):h for h in range(16)}

def recover(transcript):
    if len(transcript)!=3:raise ValueError('exactly3 external P/C pairs required')
    if tuple(p for p,c in transcript)!=tuple(struct.pack('<QQ',0,j*0x1111111111111111) for j in Q):raise ValueError('frozen nonadaptive Q required')
    zs=[]
    for p,c in transcript:
        l,r=struct.unpack('<QQ',p);a,_=struct.unpack('<QQ',c);zs.append(inverse_linear(inverse_odd(a^r)^l))
    k0=cm=0
    for i in range(16):
        z0,z1,z6=((z>>(4*i))&15 for z in zs);h=LOOKUP.get((z1^z0,z6^z0))
        if h is None:raise NoCandidate('three-query nibble signature absent')
        k0|=h<<(4*i);cm|=(z0^ref.S[h])<<(4*i)
    k1=cm^ref.rol(cm,11)^ref.rol(cm,37);p,c=transcript[0];l,r=struct.unpack('<QQ',p);a,b=struct.unpack('<QQ',c);u=l^ref.even(r^k0);k2=a^inverse_even(b^u);keys=(k0,k1,k2)
    if any(ref.encrypt(keys,p,3)!=c for p,c in transcript):raise NoCandidate('full replay rejected')
    return keys,dict(attack_queries=3,transcript_bytes=96,preprocessing_entries=16,preprocessing_sbox_lookups=48,online_nibble_lookups=16,online_mask_sbox_lookups=16,inverse_G=3,inverse_M=3,inverse_E=1,full_three_round_replays=3)

def batch(a,start,end):
    fixtures=[];cases=[]
    for j in range(start,end):
        k=sample3('recovery3/key',j,0,0,32);t=sample3('recovery3/tweak',j,0,0,16);ps=chosen_plaintexts()+[sample3('recovery3/verification',j,3,i,16) for i in range(4)];fixtures.append((k,t,ps));cases.extend((k,t,p) for p in ps)
    rows=c_oracle(a.build_dir,cases,a.config);times=[];old_times=[];witness=None;cost=None;peak=None
    for off,(k,t,ps) in enumerate(fixtures):
        rr=rows[off*20:(off+1)*20];external=tuple((ps[i],bytes.fromhex(rr[i]['trace'][3])) for i in Q);legacy=tuple((ps[i],bytes.fromhex(rr[i]['trace'][3])) for i in range(16))
        begin=time.perf_counter();recovered,cost=recover(external);times.append(time.perf_counter()-begin);begin=time.perf_counter();old,_=legacy_recover3(legacy);old_times.append(time.perf_counter()-begin)
        assert recovered==old==tuple(int(v,16) for v in rr[0]['sk'][:3])==ref.schedule(k,t)[:3]
        for i in range(16,20):assert ref.encrypt(recovered,ps[i],3).hex()==rr[i]['trace'][3]
        if off==0:
            tracemalloc.start();recover(external);_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
            witness=dict(fixture=start+off,transcript=[dict(plain=p.hex(),cipher=c.hex()) for p,c in external],subkeys=[f'{x:016x}' for x in recovered],verification=[dict(plain=ps[i].hex(),cipher=rr[i]['trace'][3]) for i in range(16,20)])
    return dict(executed=end-start,oracle_queries=3*(end-start),verification_queries=4*(end-start),unique_C_oracle_pairs=20*(end-start),legacy_comparison_queries=16*(end-start),shared_training_queries=3*(end-start),failures=0,recovery_seconds=times,legacy_recovery_seconds=old_times,python_attack_additional_peak_bytes=peak,cost=cost,witness=witness)

def run(s,a):
    n=2 if s.profile=='smoke' else 1024;rows=[]
    for start in range(0,n,16):
        end=min(n,start+16);rows.append(s.task('recovery3-reduced',dict(start=start,end=end,n=end-start,rounds=3,partition='attack+verification'),lambda start=start,end=end:batch(a,start,end)))
    times=[t for r in rows for t in r['recovery_seconds']];old=[t for r in rows for t in r['legacy_recovery_seconds']]
    import statistics
    return dict(execution_status='completed',scientific_outcome='SK0,SK1,SK2 recovered from3 external nonadaptive CPA pairs on all actual schedule fixtures',grade='verified_candidate',executed=n,oracle_queries=3*n,verification_queries=4*n,unique_C_oracle_queries=20*n,baseline_comparison_queries=16*n,shared_training_queries=3*n,failures=0,cost=rows[0]['cost'],median_seconds=statistics.median(times),legacy_median_seconds=statistics.median(old),additional_python_peak_bytes_max=max(r['python_attack_additional_peak_bytes'] for r in rows),memory_scope='tracemalloc additional attack allocations excluding preexisting transcript, C process and interpreter; not total RSS',rows=rows,limitation='restricted-query local uniqueness only; no master key or other tweak key recovery')
HANDLERS={'recovery3-reduced':run}
