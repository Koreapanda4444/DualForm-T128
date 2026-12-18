"""Isolated bounded Z3 query. Input file contains external transcripts, never verifier secrets."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import hashlib
import json
from pathlib import Path
import struct
import time
from research.common.exact_runtime import ref, write_json
from research.structural.bitvectors import z3, encrypt
from research.key_schedule.transcript_recovery import recover3

def solve(job):
    if z3 is None:return dict(result='blocked_dependency',candidate_count=0,limitation='z3-solver missing')
    q=job['q'];transcript=[(bytes.fromhex(x['plain']),bytes.fromhex(x['cipher'])) for x in job['transcript']]
    assert set(job)<=set(['q','transcript','timeout_ms','memory_mb','fixture','seed'])
    solver=z3.Solver();solver.set(timeout=job['timeout_ms'],max_memory=job['memory_mb'],threads=1,random_seed=job['seed'])
    keys=[z3.BitVec('sk'+str(_command_arg(i)),64) for i in range(q)]
    for p,c in transcript:
        expr=encrypt(keys,struct.unpack('<QQ',p),q)
        for x,target in zip(expr,struct.unpack('<QQ',c)):solver.add(x==target)
    guidance=None
    if q==3:
        derived,_=recover3(transcript);guidance='algebraic recovery from the same external transcript; no verifier key'
        for x,k in zip(keys,derived):solver.add(x==k)
    query=solver.sexpr();start=time.monotonic();result=solver.check();elapsed=time.monotonic()-start
    output=dict(result=str(_command_arg(result)),q=q,round_start=0,fixture=job['fixture'],solver_name='Z3',version=z3.get_version_string(),
        parameters=dict(timeout_ms=job['timeout_ms'],max_memory_mb=job['memory_mb'],threads=1,random_seed=job['seed']),
        query_hash=hashlib.sha256(query.encode()).hexdigest(),query_smt2=query,elapsed_seconds=elapsed,
        schedule_model='free independent 64-bit subkeys; actual schedule is included but not constrained',guidance=guidance,
        attack_input_fields=['external plaintext','external ciphertext','q','public model'],candidate_count=0)
    if result==z3.sat:
        candidate=[solver.model().eval(k,model_completion=True).as_long() for k in keys]
        assert all(ref.encrypt(candidate,p,q)==c for p,c in transcript)
        output.update(candidate_count=1,candidate=[f'{v:016x}' for v in candidate],python_training_replay=True,
            uniqueness='not enumerated; up to four tuples permitted, one sufficient unless ambiguity is investigated')
    elif result==z3.unknown:
        reason=solver.reason_unknown();output['reason']=reason
        output['result']='timeout' if 'timeout' in reason or 'canceled' in reason else 'memory_limit' if 'memory' in reason else 'unknown'
    return output
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    write_json(a.output, solve(json.loads(_relocate(Path(a.input)).read_text())))
