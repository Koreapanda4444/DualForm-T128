
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import struct
import time
from fractions import Fraction
from research.key_schedule.transcript_recovery import chosen_plaintexts, recover3, NoCandidate
from research.common.exact_runtime import sample2, c_oracle, ref

def peel(transcript,last_key):
    result=[]
    for p,c in transcript:
        l,r=struct.unpack('<QQ',c)
        result.append((p,struct.pack('<QQ',r^ref.odd(l^last_key),l)))
    return tuple(result)

def run(s,a):
    n=16 if s.profile=='smoke' else 4096
    def compute():
        k=sample2('peeling/key',0,0,0,32);t=sample2('peeling/tweak',0,0,0,16)
        ps=chosen_plaintexts()+[sample2('peeling/verification',0,4,i,16) for i in range(4)]
        rows=c_oracle(a.build_dir,[(k,t,p) for p in ps],a.config)
        transcript=tuple((p,bytes.fromhex(row['trace'][4])) for p,row in zip(ps[:16],rows[:16]))
        # Known-secret correctness check is explicitly separated from the public search.
        actual=tuple(int(v,16) for v in rows[0]['sk'][:4])
        recovered,_=recover3(peel(transcript,actual[3]));assert recovered==actual[:3]
        start=time.monotonic();survivors=[];rejected=0;checks=0
        for h in range(n):
            try:keys,_=recover3(peel(transcript,h))
            except NoCandidate:rejected+=1;continue
            keys=(*keys,h);valid=True
            for p,row in zip(ps[16:],rows[16:]):
                checks+=1
                if ref.encrypt(keys,p,4).hex()!=row['trace'][4]:valid=False;break
            if valid:survivors.append([f'{v:016x}' for v in keys])
        elapsed=time.monotonic()-start
        return dict(executed=n,execution_status='partial_search',scientific_outcome='finite natural last-key interval searched',
            oracle_queries=16,verification_queries=4 if checks else 0,verifier_checks=checks,guessed_bits=64,
            candidate_interval=[0,n],total_candidate_space=str(_command_arg(1<<64)),coverage=str(_command_arg(Fraction(n,1<<64))),rejected=rejected,
            candidates=survivors,candidate_count=len(survivors),known_key_diagnostic_passed=True,
            actual_key_in_interval=actual[3]<n,diagnostic_is_attack_success=False,
            elapsed_seconds=elapsed,seconds_per_candidate=elapsed/n,
            extrapolated_full_search_seconds=(elapsed/n)*(1<<64),
            limitation='2^64 candidates times candidate recovery/verification work; extrapolation is not an executed search or a master-key attack')
    return s.task('peeling',dict(partition='natural-interval',n=n,start=0,rounds=4),compute)
HANDLERS={'peeling':run}
