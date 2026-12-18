"""Preserve joint carries; never multiply the two G marginals."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

from collections import Counter
import json
from research.common.structure_runtime import ref, sample3, word
MASK=(1<<32)-1

def carry(x):
    a=x&MASK;b=ref.rol(x>>32,7,32);s=(a+b)&MASK
    return (a&b)|((a|b)&(~s&MASK))
def cin(c,k):return (c>>(k-1))&1 if k else 0

def detail(x,y,c,d,k):
    dv=ref.odd(x)^ref.odd(x^d);ey=ref.even(y);dw=d^ey^ref.even(y^dv);z=x^ey^c;h=(k-28)%32
    ck=cin(carry(z),k)^cin(carry(z^dw),k);ch=cin(carry(z),h)^cin(carry(z^dw),h)
    nc=((dv>>k)^(dw>>k)^(dw>>(32+(k-7)%32))^(dw>>(32+(k-17)%32))^(dw>>h)^(dw>>(32+(k-3)%32)))&1
    return nc,ck^ch

def toy(width):
    # Separate width-8 G diagnostic (two 4-bit halves), not the 64-bit cipher.
    mask=(1<<width)-1;S=ref.S
    def rot(x,r):r%=width;return ((x<<r)|(x>>((width-r)%width)))&mask
    def g(x):
        a=x&mask;b=x>>width;a=(a+rot(b,7))&mask;b^=rot(a,11);a^=rot(b,17);b=(b+rot(a,5))&mask;return a|(b<<width)
    def e(x):return S[x&15]|(S[(x>>4)&15]<<4)
    hist=[]
    for c in (0,255):
        counts=Counter()
        for x in range(256):
            for y in range(256):
                dv=g(x)^g(x^4);dw=4^e(y)^e(y^dv);z=x^e(y)^c;ds=dv^g(z)^g(z^dw);counts[(ds>>1)&1]+=1
        hist.append(dict(c=c,counts=[counts[0],counts[1]],denominator=65536))
    return hist

def run(s,a):
    def compute():
        checks=0
        for j in range(256):
            x,y,c=(word(sample3('dependencies/'+v,j,0,0,8)) for v in ('x','y','c'))
            for ib,k in ((26,17),(27,28)):
                from research.structural.identities import formula
                nc,cp=detail(x,y,c,1<<ib,k);assert nc^cp==(formula(x,y,c,1<<ib)>>k)&1;checks+=1
        from research.algebraic.carry import analyze
        from research.common.structure_runtime import executable
        old=analyze(executable(a.build_dir,'carry_worker',a.config),3)
        toy_rows=toy(4)
        import subprocess
        c_counts=json.loads(subprocess.check_output([executable(a.build_dir,'structure_worker',a.config),'toy'],text=True))
        assert c_counts==[r['counts'][1] for r in toy_rows]
        return dict(executed=checks,grade='exact',low_half_carry_identity_checks=checks,four_round_control=old['exact_four_round_flip'],toy=toy_rows,independent_c_toy=True,limitation='toy G is 8 bits with rotations modulo4 and E is two S boxes without original M; counts do not bound full cipher')
    return s.task('dependencies',{'partition':'deterministic'},compute)
HANDLERS={'dependencies':run}
