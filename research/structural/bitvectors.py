"""Exact fixed-width models. Z3 is optional and remains a research-only dependency."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
from functools import reduce
import operator
import struct
from research.common.exact_runtime import ref, sample2, c_oracle
try:
    import z3
except ImportError:
    z3=None

def substitute(x):
    mask=z3.BitVecVal(0x1111111111111111,64)
    planes=[z3.LShR(x,i)&mask for i in range(4)];outputs=[]
    for b in range(4):
        coeff=[(ref.S[v]>>b)&1 for v in range(16)]
        for i in range(4):
            for v in range(16):
                if v&(1<<i):coeff[v]^=coeff[v^(1<<i)]
        terms=[]
        for m,c in enumerate(coeff):
            if c:terms.append(reduce(operator.and_,[planes[i] for i in range(4) if m&(1<<i)],mask))
        outputs.append(reduce(operator.xor,terms) << b)
    return reduce(operator.or_,outputs)

def even(x):
    y=substitute(x);return y^z3.RotateLeft(y,11)^z3.RotateLeft(y,37)

def odd(x):
    a,b=z3.Extract(31,0,x),z3.Extract(63,32,x)
    a=a+z3.RotateLeft(b,7);b=b^z3.RotateLeft(a,11);a=a^z3.RotateLeft(b,17);b=b+z3.RotateLeft(a,5)
    return z3.Concat(b,a)

def encrypt(keys,plain,q,start=0):
    l,r=[z3.BitVecVal(v,64) if isinstance(v,int) else v for v in plain]
    for i in range(q):l,r=r,l^(odd if (start+i)&1 else even)(r^keys[i])
    return l,r

def impossible_five():
    alpha=z3.BitVec('alpha',64);s=z3.Solver();s.set(timeout=120000)
    ds=[(alpha,z3.BitVecVal(0,64))]
    for i in range(5):
        l,r=ds[-1];f=z3.BitVec('delta_f_'+str(_command_arg(i)),64)
        s.add(z3.If(r==0,f==0,f!=0));ds.append((r,l^f))
    s.add(alpha!=0,ds[-1][0]==0,ds[-1][1]==alpha)
    result=s.check();assert result==z3.unsat
    exact=z3.Solver();exact.set(timeout=120000)
    exact.add(*s.assertions())
    keys=[z3.BitVec('impossible_key_'+str(_command_arg(i)),64) for i in range(5)]
    left,right=z3.BitVec('p_left',64),z3.BitVec('p_right',64)
    first=(left,right);second=(left^alpha,right)
    for i in range(5):
        f=odd if i&1 else even
        first=(first[1],first[0]^f(first[1]^keys[i]))
        second=(second[1],second[0]^f(second[1]^keys[i]))
        exact.add(ds[i+1][0]==first[0]^second[0],ds[i+1][1]==first[1]^second[1])
    exact_result=exact.check();assert exact_result==z3.unsat
    # This is the permutation-function overapproximation; every exact E/G instance embeds into it.
    return dict(result=str(_command_arg(result)),model='64-bit Feistel difference overapproximation with proved bijectivity constraints',
        implication='UNSAT of this overapproximation implies no exact E/G schedule realizes the target',query_hash=__import__('hashlib').sha256(s.sexpr().encode()).hexdigest(),proof_checker='not used; not unsat_proof_checked',exact_model_result=str(_command_arg(exact_result)),exact_query_hash=__import__('hashlib').sha256(exact.sexpr().encode()).hexdigest(),exact_model_note='exact 64-bit E/G constraints plus independently proved bijectivity lemmas; unrestricted same keys for both encryptions')

def run(s,a):
    if z3 is None:return dict(execution_status='blocked_dependency',limitation='z3-solver is not installed')
    def compute():
        count=0
        for j in range(32):
            x=int.from_bytes(sample2('model/word',j,0,0,8),'little');v=z3.BitVecVal(x,64)
            assert z3.simplify(even(v)).as_long()==ref.even(x)
            assert z3.simplify(odd(v)).as_long()==ref.odd(x);count+=2
        cases=[]
        for j in range(4):
            k=sample2('model/key',j,0,0,32);t=sample2('model/tweak',j,0,0,16);p=sample2('model/plain',j,0,0,16);cases.append((k,t,p))
        rows=c_oracle(a.build_dir,cases,a.config)
        for (_,_,p),row in zip(cases,rows):
            keys=[z3.BitVecVal(int(x,16),64) for x in row['sk']]
            for q in (3,4,5,6,8):
                got=encrypt(keys,struct.unpack('<QQ',p),q)
                assert struct.pack('<QQ',*(z3.simplify(x).as_long() for x in got)).hex()==row['trace'][q];count+=1
        return dict(executed=count,z3_version=z3.get_version_string(),exact_constant_replays=20,round_function_checks=64,
            impossible_five=impossible_five(),outcome='exact arithmetic semantics validated separately from abstract bijective proof',
            limitation='known-key constant checks are model diagnostics, not key-recovery attacks')
    return s.task('models',dict(partition='model-verification',n=84),compute)
HANDLERS={'models':run}
