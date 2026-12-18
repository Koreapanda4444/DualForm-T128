
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import json
from pathlib import Path
import struct
import subprocess
import sys
import time
from research.key_schedule.transcript_recovery import chosen_plaintexts
from research.common.exact_runtime import ROOT, sample2, c_oracle, executable, ref, write_json, sha
from research.common.checkpoints import BudgetExhausted

def c_replay(a,keys,records,q):
    keyhex=struct.pack('<'+'Q'*q,*keys).hex()
    payload=''.join(f'{q} {r["plain"]} {keyhex}\n' for r in records)
    result=subprocess.run([executable(a.build_dir,'transcript_replay',a.config)],input=payload,text=True,capture_output=True,check=True)
    assert result.stdout.splitlines()==[r['cipher'] for r in records]

def run(s,a):
    try:import z3
    except ImportError:return dict(execution_status='blocked_dependency',limitation='optional pinned z3-solver missing')
    invocation_start=time.monotonic()
    rounds=[3] if s.profile=='smoke' else [3,4,5,6,8];fixtures=1 if s.profile=='smoke' else 4
    rows=[];params=[dict(q=q,j=j,n=16,rounds=q,partition='solver-training') for q in rounds for j in range(fixtures)]
    def query(p):
        q,j=p['q'],p['j'];k=sample2('solver/key',j,0,0,32);t=sample2('solver/tweak',j,0,0,16)
        ps=chosen_plaintexts()+[sample2('solver/verification',j,q,i,16) for i in range(4)]
        oracle=c_oracle(a.build_dir,[(k,t,x) for x in ps],a.config)
        external=[dict(plain=x.hex(),cipher=row['trace'][q]) for x,row in zip(ps,oracle)]
        job=dict(q=q,fixture=j,transcript=external[:16],timeout_ms=min(120000,max(1,int(s.remaining()*1000))),memory_mb=640,seed=0)
        folder=s.out/'solver'/(f'q{q}-j{j}');_relocate(folder).mkdir(parents=True, exist_ok=True)
        write_json(folder/'input.json',job);start=time.monotonic()
        proc=subprocess.run([sys.executable, str(_command_arg(_REPO_ROOT / 'research/key_schedule/solver_job.py')), '--input', str(_command_arg(folder / 'input.json')), '--output', str(_command_arg(folder / 'result.json'))], capture_output=True, text=True, timeout=min(150, s.remaining() + 10))
        if proc.returncode:raise RuntimeError('solver process error: '+proc.stderr[-2000:])
        result=json.loads(_relocate(folder / 'result.json').read_text());model=result.pop('query_smt2',None)
        if model is not None:_relocate(folder / 'query.smt2').write_text(model)
        result.update(executed=16,oracle_queries=16,verification_queries=4 if result['candidate_count'] else 0,process_elapsed_seconds=time.monotonic()-start,
            query_file=str(_command_arg((folder/'query.smt2').relative_to(s.out))),transcript=external[:16],verification_transcript=external[16:])
        if result['candidate_count']:
            keys=[int(x,16) for x in result['candidate']]
            for rec in external[:16]:assert ref.encrypt(keys,bytes.fromhex(rec['plain']),q).hex()==rec['cipher']
            predicted=[dict(plain=rec['plain'],cipher=ref.encrypt(keys,bytes.fromhex(rec['plain']),q).hex()) for rec in external]
            c_replay(a,keys,predicted,q)
            verification_passed=all(x['cipher']==y['cipher'] for x,y in zip(predicted[16:],external[16:]))
            expected=[int(v,16) for v in oracle[0]['sk'][:q]]
            result.update(independent_replay_status='Python+C candidate replay matched',withheld_verification_passed=verification_passed,matches_actual_subkeys=keys==expected,
                scientific_outcome='rejected by withheld plaintexts' if not verification_passed else 'actual prefix subkeys recovered' if keys==expected else 'transcript-equivalent free-subkey tuple')
        else:result['scientific_outcome']='bounded free-subkey search unresolved' if result['result'] not in ('unsat',) else 'UNSAT in recorded free-subkey transcript model'
        return result
    results=s.parallel('solver',params,query)
    total=sum(x['elapsed_seconds'] for x in results);assert total<=3600+5
    return dict(executed=len(results),requested=len(params),query_results=results,solver_query_seconds_sum=total,
        current_invocation_wall_seconds=time.monotonic()-invocation_start,workers=s.workers,
        memory_budget='4GiB aggregate; each of at most4 Z3 processes limited to640MiB; worker Python overhead additional',
        scientific_outcome='per-query states retained; no master-key schedule relation assumed',
        limitation='SAT does not prove actual-master-key preimage; timeout does not imply security')
HANDLERS={'solver':run}
