"""Registered structural reductions, isolated solver processes and withheld replay."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import json
from pathlib import Path
import subprocess
import sys
import time
from research.common.structure_runtime import sample3, c_oracle, write_json, ref
from research.key_schedule.signatures import Q
import struct
from research.key_schedule.solver_search import c_replay

def query(s,a,p):
    q,j=p['rounds'],p['j'];k=sample3('reduced-search/key',j,q,0,32);t=sample3('reduced-search/tweak',j,q,0,16);ps=[struct.pack('<QQ',0,v*0x1111111111111111) for v in Q]+[sample3('reduced-search/verification',j,q,i,16) for i in range(8)];rows=c_oracle(a.build_dir,[(k,t,p) for p in ps],a.config);external=[dict(plain=p.hex(),cipher=row['trace'][q]) for p,row in zip(ps,rows)]
    folder=s.out/'reduced-search'/f'q{q}-j{j}';_relocate(folder).mkdir(parents=True, exist_ok=True);ms=min(120000,max(1,int(s.remaining()*1000))) if s.profile=='standard' else 50
    job=dict(q=q,fixture=j,transcript=external[:3],timeout_ms=ms,memory_mb=512);write_json(folder/'input.json',job);start=time.monotonic()
    proc=subprocess.run([sys.executable, str(_command_arg(_REPO_ROOT / 'research/key_schedule/reduced_job.py')), '--input', str(_command_arg(folder / 'input.json')), '--output', str(_command_arg(folder / 'result.json'))], capture_output=True, text=True, timeout=min(ms / 1000 + 30, s.remaining() + 30))
    if proc.returncode:raise RuntimeError(proc.stderr[-2000:])
    r=json.loads(_relocate(folder / 'result.json').read_text());query_smt=r.pop('query_smt2');_relocate(folder / 'query.smt2').write_text(query_smt)
    r.update(process_seconds=time.monotonic()-start,oracle_queries=3,verification_queries=8 if r['candidate_count'] else 0,verification_generated=8,transcript=external[:3],verification_transcript=external[3:])
    if r['candidate_count']:
        keys=[int(x,16) for x in r['candidate']];pred=[dict(plain=x['plain'],cipher=ref.encrypt(keys,bytes.fromhex(x['plain']),q).hex()) for x in external];c_replay(a,keys,pred,q)
        r['verification_passed']=all(x==y for x,y in zip(pred[3:],external[3:]));r['matches_actual_subkeys']=keys==[int(x,16) for x in rows[0]['sk'][:q]];r['scientific_outcome']='actual subkeys recovered' if r['verification_passed'] and r['matches_actual_subkeys'] else 'equivalent transcript tuple' if r['verification_passed'] else 'rejected by withheld verification'
    else:r['scientific_outcome']='bounded structural model unresolved' if r['result'] in ('timeout','memory_limit','unknown') else r['result']
    return r

def run(s,a):
    t0=time.monotonic();params=[dict(rounds=q,j=j,n=3,partition='reduced-solver') for q in ((4,) if s.profile=='smoke' else (4,5)) for j in range(1 if s.profile=='smoke' else 4)]
    rows=s.parallel('reduced-search',params,lambda p:query(s,a,p))
    return dict(execution_status='completed',scientific_outcome='bounded structurally reduced last-key searches executed',grade='unresolved' if any(r['result'] in ('timeout','memory_limit','unknown') for r in rows) else 'observed',executed=len(rows),rows=rows,query_seconds_sum=sum(r['query_seconds'] for r in rows),wall_seconds=time.monotonic()-t0,workers=s.workers,memory_policy='at most4 isolated processes,512MiB solver allocator each; measured process RSS where available, no guaranteed aggregate OS cap',limitation='q4 residual64 bits and q5 residual128 bits; transcript-fit tuple is not master-key recovery; no q6 expansion because no confirmed shorter general recovery')
def model_verification(s,a):
    def compute():
        import z3
        from research.key_schedule.reduced_job import build_model, invG, invE
        from research.common.structure_runtime import inverse_even, inverse_odd, word
        count=0
        for q in (4,5):
            for j in range(1 if s.profile=='smoke' else 4):
                k=sample3('reduced-search/key',j,q,0,32);t=sample3('reduced-search/tweak',j,q,0,16);ps=[struct.pack('<QQ',0,v*0x1111111111111111) for v in Q];oracle=c_oracle(a.build_dir,[(k,t,p) for p in ps],a.config);external=[dict(plain=p.hex(),cipher=r['trace'][q]) for p,r in zip(ps,oracle)];truth=ref.schedule(k,t)
                solver,variables,prefix=build_model(dict(q=q,fixture=j,transcript=external,timeout_ms=50,memory_mb=512));sub=[(variables[0],z3.BitVecVal(truth[3],64))]
                if q==5:sub.append((variables[1],z3.BitVecVal(truth[4],64)))
                assert all(z3.is_true(z3.simplify(z3.substitute(expr,*sub))) for expr in solver.assertions())
                assert [z3.simplify(z3.substitute(expr,*sub)).as_long() for expr in prefix]==list(truth[:3]);count+=1
        for j in range(16):
            x=word(sample3('reduced-model/inverse',j,0,0,8));v=z3.BitVecVal(x,64);assert z3.simplify(invG(v)).as_long()==inverse_odd(x);assert z3.simplify(invE(v)).as_long()==inverse_even(x)
        return dict(executed=count,grade='exact',scientific_outcome='all actual scheduled tuples satisfy reduced constraints and derived prefix',inverse_constant_checks=32,limitation='known-key model diagnostics only, not attack success or solver guidance')
    return s.task('reduced-model-verification',{'partition':'known-key-model-diagnostic'},compute)
HANDLERS={'reduced-search':run,'reduced-model-verification':model_verification}
