
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
from collections import defaultdict
from fractions import Fraction
import json
import subprocess
from research.common.exact_runtime import executable, ref

def distribution(width,alpha,beta,lo=0,hi=None):
    hi=width-1 if hi is None else hi
    assert 0<=lo<=hi<width
    states={(0,0,0):1}
    for i in range(hi+1):
        nxt=defaultdict(int)
        for (c,cp,d),count in states.items():
            for a in (0,1):
                for b in (0,1):
                    s=a+b+c;sp=(a^((alpha>>i)&1))+(b^((beta>>i)&1))+cp
                    nd=d|(((s^sp)&1)<<(i-lo)) if i>=lo else d
                    nxt[s>>1,sp>>1,nd]+=count
        states=nxt;assert sum(states.values())==4**(i+1)
    counts=[0]*(1<<(hi-lo+1))
    for (_,_,d),count in states.items():counts[d]+=count
    return counts,4**(hi+1)

def analyze(exe,maxwidth):
    proc=subprocess.Popen([exe,str(_command_arg(maxwidth))],stdout=subprocess.PIPE,text=True)
    evaluations=cases=0
    for line in proc.stdout:
        w,a,b,*expected=json.loads(line);counts,denom=distribution(w,a,b)
        assert counts==expected and sum(expected)==denom,(w,a,b)
        cases+=1;evaluations+=4**w
    assert proc.wait()==0
    counts,denom=distribution(32,1<<10,17,20,23)
    independent=json.loads(subprocess.check_output([exe,'observed'],text=True))
    assert counts==independent
    fractions={str(_command_arg(i)):str(_command_arg(Fraction(n,denom))) for i,n in enumerate(counts) if n}
    assert fractions=={'0':'1023/1024','1':'1/2048','3':'1/4096','7':'1/8192','15':'1/8192'}
    flip={d:Fraction(sum(((ref.S[x]^ref.S[x^d])>>2)&1 for x in range(16)),16) for d in (0,1,3,7,15)}
    failure=sum(Fraction(counts[d],denom)*flip[d] for d in flip)
    assert failure==Fraction(17,32768)
    return dict(executed=evaluations,exhaustive_cases=cases,max_width=maxwidth,denominator=denom,raw_nibble_counts=counts,
        exact_nibble_probabilities=fractions,sbox_bit2_flip={str(_command_arg(k)):str(_command_arg(v)) for k,v in flip.items()},
        exact_four_round_flip=str(_command_arg(1-failure)),exact_fraction_decimal=float(1-failure),independent_c_replay=True,
        ignored_upper_bits='bits24..31 cannot affect lower sum bits; integrating them multiplies numerator and denominator by 4^8',
        outcome='exact local addition marginal and S-box composition; full-cipher independence proved separately')

def run(s,a):
    w=3 if s.profile=='smoke' else 6
    return s.task('carry',dict(partition='exact',max_width=w),lambda:analyze(executable(a.build_dir,'carry_worker',a.config),w))
HANDLERS={'carry':run}
