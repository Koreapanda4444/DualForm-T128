"""Certified weak activity bounds; optimality belongs to the stated relaxation only."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import hashlib
import json
from pathlib import Path
import z3
from research.common.structure_runtime import ref, sample3, word
from research.structural.bitvectors import encrypt
from research.structural.propagation import linear_relaxation
STATES=((0,1),(1,0),(1,1))

def next_states(st,linear=False):
    l,r=st
    if linear:l,r=r,l
    rights=[l] if not r else [1] if not l else [0,1]
    out=[(r,v) for v in rights]
    return [(r,l) for l,r in out] if linear else out

def dp(q,start,objective='word',linear=False):
    costs={st:(0,[st]) for st in STATES}
    for i in range(q):
        nxt={}
        for st,(cost,path) in costs.items():
            active=st[0] if linear else st[1];add=active if objective=='word' or (start+i)%2==0 else 0
            for ns in next_states(st,linear):
                value=(cost+add,path+[ns])
                if ns not in nxt or value<nxt[ns]:nxt[ns]=value
        costs=nxt
    return min(costs.values())

def certificate(q,start,objective='word',linear=False):
    lo,path=dp(q,start,objective,linear);s=z3.Solver();xs=[z3.Bools(f'bL{i} bR{i}') for i in range(q+1)]
    for l,r in xs:s.add(z3.Or(l,r))
    for i in range(q):
        clauses=[]
        for st in STATES:
            for ns in next_states(st,linear):clauses.append(z3.And(*[x==bool(v) for x,v in zip(xs[i]+xs[i+1],st+ns)]))
        s.add(z3.Or(*clauses))
    terms=[z3.If(xs[i][0 if linear else 1],1,0) for i in range(q) if objective=='word' or (start+i)%2==0];score=z3.Sum(*terms)
    s.push();s.add(score<lo);query=s.sexpr();assert s.check()==z3.unsat;s.pop();s.add(score==lo);assert s.check()==z3.sat
    return dict(start=start,rounds=q,model='bijective word-activity relaxation; E/G distinctions only in objective',objective=objective,lower_bound=lo,relaxation_optimal=True,actual_optimality='not established',grade='certified_bound',witness_activity_path=path,strict_lower_query_result='unsat',strict_lower_query_sha256=hashlib.sha256(query.encode()).hexdigest(),proof_checker='independent 3-state dynamic program; no external solver certificate')

def compatibility(v,q):
    ib,k=26+v,(17,28)[v];keys=ref.schedule(sample3('compatibility/key',v,0,0,32),sample3('compatibility/tweak',v,0,0,16))
    for i in range(64):
        p=sample3('compatibility/plain',v,q,i,16);l,r=word(p[:8]),word(p[8:]);x,y=l,r;xx,yy=l^(1<<ib),r
        for j in range(q):f=ref.odd if j&1 else ref.even;x,y=y,x^f(y^keys[j]);xx,yy=yy,xx^f(yy^keys[j])
        if ((x^xx)>>k)&1:break
    else:raise AssertionError('no compatibility witness')
    aa=encrypt([z3.BitVecVal(k,64) for k in keys],(l,r),q);bb=encrypt([z3.BitVecVal(k,64) for k in keys],(l^(1<<ib),r),q)
    assert [z3.simplify(z).as_long() for z in aa]==[x,y];assert [z3.simplify(z).as_long() for z in bb]==[xx,yy]
    return dict(candidate='AB'[v],start=0,rounds=q,grade='verified_candidate',status='feasible',meaning='one exact paired-state witness with target output L bit=1, not a high-probability trail',key=sample3('compatibility/key',v,0,0,32).hex(),tweak=sample3('compatibility/tweak',v,0,0,16).hex(),plain=p.hex(),output_delta=[f'{x^xx:016x}',f'{y^yy:016x}'])

def run(s,a):
    def compute():
        rounds=(2,4) if s.profile=='smoke' else (2,4,6,8,12,16,24)
        activity=[certificate(q,start,obj) for start in (0,1) for q in rounds for obj in ('word','E-active-word')]
        linear=[]
        for start in (0,1):
            for q in ((2,4) if s.profile=='smoke' else (2,4,6,8,12)):
                row=certificate(q,start,linear=True);solver,states,local=linear_relaxation(q,start,tag=f'm{start}_{q}');solver.set(timeout=1000,max_memory=512)
                r=solver.check();row['E_LAT_G_bijective_support_status']=str(_command_arg(r))
                if r==z3.sat:
                    model=solver.model();row['relaxed_masks']=[[f'{model.eval(x,model_completion=True).as_long():016x}' for x in st] for st in states]
                    for i,(alpha,beta) in enumerate(local):
                        aa=model.eval(alpha,model_completion=True).as_long();bb=model.eval(beta,model_completion=True).as_long();assert (aa==0)==(bb==0)
                        if not (start+i)&1:
                            from research.structural.diffusion import transpose
                            from research.structural.propagation import TABLES
                            m=transpose(bb);assert all(TABLES['signed_walsh'][(aa>>(4*j))&15][(m>>(4*j))&15] for j in range(16))
                    row['replay_scope']='E LAT entries and Feistel mask constraints checked; G support remains relaxed'
                else:row['reason']=solver.reason_unknown()
                linear.append(row)
        compat=[compatibility(v,q) for v in range(2) for q in ((5,6) if s.profile=='smoke' else (5,6,7,8,10,12))]
        return dict(executed=len(activity)+len(linear)+len(compat),grade='certified_bound',activity=activity,linear=linear,compatibility=compat,scientific_outcome='weak certified activity lower bounds; no probability/hull/security bound',limitation='G-start q24 is a free 24-function structural model, not a segment requiring nonexistent actual SK24; E-active-word bound lower-bounds active S boxes by >=1 per word; fine model optimality unresolved')
    return s.task('bounds',{'partition':'structural-models'},compute)
HANDLERS={'bounds':run}
