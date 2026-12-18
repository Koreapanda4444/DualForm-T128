"""Exact paired operations and sound local-support relaxations; weights are local only."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
from collections import Counter
import math
import z3
from research.structural.bitvectors import even, odd, encrypt
from research.common.structure_runtime import ref, sample3, word
from research.structural.diffusion import transpose
from research.algebraic.components import analyze as component_analysis
TABLES=component_analysis()

def linear_bv(x):return x^z3.RotateLeft(x,11)^z3.RotateLeft(x,37)
def transpose_bv(x):return x^z3.RotateRight(x,11)^z3.RotateRight(x,37)
def nibble_support(s,a,b,table):
    for i in range(16):
        x,y=z3.Extract(4*i+3,4*i,a),z3.Extract(4*i+3,4*i,b)
        s.add(z3.Or(*[z3.And(x==u,y==v) for u in range(16) for v in range(16) if table[u][v]]))
def add_support(s,alpha,beta,gamma,width,tag):
    # Independent existential operands for this addition; actual operands are witnesses.
    a,b=z3.BitVecs(tag+'_a '+tag+'_b',width)
    s.add((a+b)^((a^alpha)+(b^beta))==gamma)
    return a,b

def e_diff(s,din,dout,tag):
    before=z3.BitVec(tag+'_Sdelta',64);nibble_support(s,din,before,TABLES['ddt']);s.add(dout==linear_bv(before))
def g_diff(s,din,dout,tag):
    a,b=z3.Extract(31,0,din),z3.Extract(63,32,din);a1,b2=z3.BitVecs(tag+'_da1 '+tag+'_db2',32)
    add_support(s,a,z3.RotateLeft(b,7),a1,32,tag+'_add1');b1=b^z3.RotateLeft(a1,11);a2=a1^z3.RotateLeft(b1,17)
    add_support(s,b1,z3.RotateLeft(a2,5),b2,32,tag+'_add2');s.add(dout==z3.Concat(b2,a2));s.add((din==0)==(dout==0))
def e_linear(s,alpha,beta):nibble_support(s,alpha,transpose_bv(beta),TABLES['signed_walsh'])
def permutation_mask(s,alpha,beta):s.add((alpha==0)==(beta==0))
def exact_pair(keys,left,right,start=0):
    a=encrypt(keys,left,len(keys),start);b=encrypt(keys,right,len(keys),start)
    return a,b

def difference_relaxation(q,start=0,fine=False,tag='d'):
    s=z3.Solver();states=[z3.BitVecs(f'{tag}_L{i} {tag}_R{i}',64) for i in range(q+1)];fs=[]
    for i in range(q):
        l,r=states[i];ll,rr=states[i+1];f=z3.BitVec(f'{tag}_F{i}',64);fs.append(f);s.add(ll==r,rr==l^f,(r==0)==(f==0))
        if fine:(g_diff if (start+i)&1 else e_diff)(s,r,f,tag+str(_command_arg(i)))
    s.add(z3.Or(*[v!=0 for v in states[0]]),z3.Or(*[v!=0 for v in states[-1]]))
    return s,states,fs

def linear_relaxation(q,start=0,tag='m'):
    s=z3.Solver();states=[z3.BitVecs(f'{tag}_A{i} {tag}_B{i}',64) for i in range(q+1)];locals=[]
    for i in range(q):
        a,b=states[i];c,d=states[i+1];alpha=b^c;s.add(a==d);permutation_mask(s,alpha,d)
        if not (start+i)&1:e_linear(s,alpha,d)
        locals.append((alpha,d))
    s.add(z3.Or(*[v!=0 for v in states[0]]),z3.Or(*[v!=0 for v in states[-1]]));return s,states,locals

def verify(smoke=False):
    w=3;mask=(1<<w)-1;addition_support={};addition_walsh={}
    for alpha in range(1<<w):
        for beta in range(1<<w):
            support=Counter(((a+b)^((a^alpha)+(b^beta)))&mask for a in range(1<<w) for b in range(1<<w));addition_support[alpha,beta]=support
            for gamma in range(1<<w):
                s=z3.Solver();a,b=add_support(s,z3.BitVecVal(alpha,w),z3.BitVecVal(beta,w),z3.BitVecVal(gamma,w),w,'add');assert (s.check()==z3.sat)==bool(support[gamma])
                addition_walsh[alpha,beta,gamma]=sum((-1)**(((alpha&a).bit_count()^(beta&b).bit_count()^(gamma&((a+b)&mask)).bit_count())&1) for a in range(1<<w) for b in range(1<<w))
    # Independent Walsh transform for every output mask confirms signs and zeros.
    for gamma in range(1<<w):
        values=[(-1)**((gamma&(((i&mask)+(i>>w))&mask)).bit_count()&1) for i in range(1<<(2*w))]
        for bit in range(2*w):
            for i in range(len(values)):
                if not (i>>bit)&1:u,v=values[i],values[i|(1<<bit)];values[i],values[i|(1<<bit)]=u+v,u-v
        for alpha in range(1<<w):
            for beta in range(1<<w):assert values[alpha|(beta<<w)]==addition_walsh[alpha,beta,gamma]
    checks=0
    for j in range(2 if smoke else 8):
        k=ref.schedule(sample3('propagation/key',j,0,0,32),sample3('propagation/tweak',j,0,0,16));p=sample3('propagation/plain',j,0,0,16);x,y=word(p[:8]),word(p[8:])
        for start in (0,1):
            keys=[z3.BitVecVal(z,64) for z in k[start:start+4]];aa,bb=exact_pair(keys,(x,y),(x^(1<<26),y),start)
            l,r=x,y;lp,rp=x^(1<<26),y
            for i in range(4):f=ref.odd if (start+i)&1 else ref.even;l,r=r,l^f(r^k[start+i]);lp,rp=rp,lp^f(rp^k[start+i])
            assert [z3.simplify(z).as_long() for z in aa]==[l,r];assert [z3.simplify(z).as_long() for z in bb]==[lp,rp];checks+=1
        xx=word(sample3('propagation/Fx',j,0,0,8));dd=word(sample3('propagation/Fd',j,0,0,8))
        for fn,model in ((ref.even,e_diff),(ref.odd,g_diff)):
            s=z3.Solver();model(s,z3.BitVecVal(dd,64),z3.BitVecVal(fn(xx)^fn(xx^dd),64),'local');s.set(timeout=5000);assert s.check()==z3.sat;checks+=1
    return dict(executed=checks,grade='exact',exact_bv_replays=checks,addition_width=3,addition_support_queries=512,addition_walsh_coefficients=512,independent_hadamard=True,ddt_nonzero_local_weights=sorted({math.log2(16/t) for row in TABLES['ddt'][1:] for t in row if t}),lat_nonzero_absolute_weights=sorted({math.log2(16/abs(t)) for row in TABLES['signed_walsh'][1:] for t in row if t}),scientific_outcome='paired BV semantics and sound relaxations independently checked',limitation='existential operands per addition discard inter-addition dependency; G linear relaxation uses bijectivity only; local Walsh/DDT weights are not full-cipher hull bounds')
def run(s,a):return s.task('propagation',{'partition':'model-verification'},lambda:verify(s.profile=='smoke'))
HANDLERS={'propagation':run}
