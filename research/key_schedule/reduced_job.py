"""One isolated reduced last-key problem; input is external P/C only."""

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
import z3
from research.common.structure_runtime import ref, write_json
from research.structural.bitvectors import even, odd, encrypt
from research.key_schedule.signatures import Q, signature
from research.key_schedule.reduced_recovery import recover

def invM(x):
    for i in range(6):x=x^z3.RotateLeft(x,(11*(1<<i))%64)^z3.RotateLeft(x,(37*(1<<i))%64)
    return x

def invG(x):
    a,b=z3.Extract(31,0,x),z3.Extract(63,32,x);b=b-z3.RotateLeft(a,5);a=a^z3.RotateLeft(b,17);b=b^z3.RotateLeft(a,11);a=a-z3.RotateLeft(b,7);return z3.Concat(b,a)
def invE(x):
    x=invM(x);parts=[];inverse=[ref.S.index(i) for i in range(16)]
    for i in range(16):
        v=z3.Extract(4*i+3,4*i,x);y=z3.BitVecVal(inverse[15],4)
        for j in range(14,-1,-1):y=z3.If(v==j,z3.BitVecVal(inverse[j],4),y)
        parts.append(y)
    return z3.Concat(*reversed(parts))

def build_model(job):
    assert set(job)=={'q','fixture','transcript','timeout_ms','memory_mb'}
    q=job['q'];assert q in (4,5) and len(job['transcript'])==3
    transcript=[(bytes.fromhex(r['plain']),bytes.fromhex(r['cipher'])) for r in job['transcript']]
    assert [p for p,c in transcript]==[struct.pack('<QQ',0,j*0x1111111111111111) for j in Q]
    solver=z3.Solver();solver.set(timeout=job['timeout_ms'],max_memory=job['memory_mb'],threads=1,random_seed=0);k3=z3.BitVec('last_G_key',64);k4=z3.BitVec('last_E_key',64) if q==5 else None
    peeled=[];zs=[]
    for p,c in transcript:
        l,r=struct.unpack('<QQ',p);a,b=(z3.BitVecVal(v,64) for v in struct.unpack('<QQ',c))
        if q==5:a,b=b^even(a^k4),a
        a,b=b^odd(a^k3),a;peeled.append((a,b));zs.append(invM(invG(a^r)^l))
    hparts=[];cmparts=[]
    for i in range(16):
        z0,z1,z6=[z3.Extract(4*i+3,4*i,z) for z in zs];conditions=[];h=z3.BitVecVal(15,4)
        for guess in reversed(range(16)):
            s1,s6=signature(guess,Q);cond=z3.And(z1^z0==s1,z6^z0==s6);conditions.append(cond);h=z3.If(cond,z3.BitVecVal(guess,4),h)
        solver.add(z3.Or(*conditions));cm=z0^z3.BitVecVal(ref.S[15],4)
        for guess in reversed(range(15)):cm=z3.If(h==guess,z0^z3.BitVecVal(ref.S[guess],4),cm)
        hparts.append(h);cmparts.append(cm)
    k0=z3.Concat(*reversed(hparts));cm=z3.Concat(*reversed(cmparts));k1=cm^z3.RotateLeft(cm,11)^z3.RotateLeft(cm,37)
    p0=struct.unpack('<QQ',transcript[0][0]);a0,b0=peeled[0];u0=z3.BitVecVal(p0[0],64)^even(z3.BitVecVal(p0[1],64)^k0);k2=a0^invE(b0^u0)
    # The signature already enforces the first two rounds. These are the remaining third-round outputs.
    for (p,_),(a,b) in zip(transcript,peeled):
        l,r=struct.unpack('<QQ',p);u=z3.BitVecVal(l,64)^even(z3.BitVecVal(r,64)^k0);solver.add(b==u^even(a^k2))
    return solver,(k3,k4),(k0,k1,k2)

def solve(job):
    solver,(k3,k4),_=build_model(job);q=job['q']
    transcript=[(bytes.fromhex(r['plain']),bytes.fromhex(r['cipher'])) for r in job['transcript']]
    query=solver.sexpr();start=time.monotonic()
    try:result=solver.check();reason=solver.reason_unknown() if result==z3.unknown else None
    except z3.Z3Exception as e:result=z3.unknown;reason=str(_command_arg(e))
    elapsed=time.monotonic()-start;status=str(_command_arg(result))
    if reason:status='memory_limit' if 'memory' in reason else 'timeout' if 'timeout' in reason or 'canceled' in reason else 'unknown'
    out=dict(q=q,fixture=job['fixture'],executed=3,result=status,reason=reason,grade='unresolved' if result==z3.unknown else 'observed',independent_key_variables=1 if q==4 else 2,independent_key_bits=64 if q==4 else 128,eliminated_subkey_bits=192,model='last-key variables; exact signature-derived SK0..2 expressions; free-subkey tuple model',query_sha256=hashlib.sha256(query.encode()).hexdigest(),query_bytes=len(query),query_smt2=query,solver_version=z3.get_version_string(),query_seconds=elapsed,timeout_ms=job['timeout_ms'],allocator_mib=job['memory_mb'],candidate_count=0)
    if result==z3.sat:
        model=solver.model();last=[model.eval(k3,model_completion=True).as_long()]+([model.eval(k4,model_completion=True).as_long()] if q==5 else []);records=[]
        for p,c in transcript:
            a,b=struct.unpack('<QQ',c)
            if q==5:a,b=b^ref.even(a^last[1]),a
            a,b=b^ref.odd(a^last[0]),a;records.append((p,struct.pack('<QQ',a,b)))
        prefix,_=recover(tuple(records));candidate=(*prefix,*last);assert all(ref.encrypt(candidate,p,q)==c for p,c in transcript)
        out.update(candidate_count=1,candidate=[f'{v:016x}' for v in candidate],training_replay=True,uniqueness='not established')
    try:
        import resource,sys
        usage=resource.getrusage(resource.RUSAGE_SELF);peak=usage.ru_maxrss;out['process_peak_rss_bytes']=peak if sys.platform=='darwin' else peak*1024;out['process_cpu_seconds']=usage.ru_utime+usage.ru_stime
    except ImportError:out['process_peak_rss_bytes']=None
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);a=p.parse_args();write_json(a.output, solve(json.loads(_relocate(Path(a.input)).read_text())))
