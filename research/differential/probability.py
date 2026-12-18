"""Sound partial counting. SAT is never a probability or an impossibility proof."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
from collections import deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time
from research.common.structure_runtime import sample3, word, ref
from research.structural.identities import formula
from research.structural.bitvectors import even, odd
import z3

def attempt(v,c,smoke=False):
    plan=json.loads(_relocate(_REPO_ROOT / 'research/experiments/registrations/structure/counting-plan.json').read_text());ib,k=26+v,(17,28)[v]
    x,y=z3.BitVecs('count_x count_y',64);d=z3.BitVecVal(1<<ib,64)
    dv=odd(x)^odd(x^d);ey=even(y);dw=d^ey^even(y^dv);zz=x^ey^z3.BitVecVal(c,64);ds=dv^odd(zz)^odd(zz^dw);event=z3.Extract(k,k,ds)==1
    queue=deque([(0,0)]);rows=[];lower=Fraction(0);upper=Fraction(1);visited=0;t0=time.monotonic()
    cap=1 if smoke else plan['max_nodes_per_model']
    while queue and visited<cap:
        depth,prefix=queue.popleft();visited+=1;statuses=[];node=dict(depth=depth,x_low_prefix=prefix)
        for value in (True,False):
            solver=z3.Solver();solver.set(timeout=plan['query_ms'],max_memory=plan['allocator_mib'])
            if depth:solver.add(z3.Extract(depth-1,0,x)==prefix)
            solver.add(event if value else z3.Not(event));query=solver.sexpr();started=time.monotonic()
            try:r=solver.check();reason=solver.reason_unknown() if r==z3.unknown else None
            except z3.Z3Exception as e:r=z3.unknown;reason=str(_command_arg(e))
            row=dict(event=value,status=str(_command_arg(r)),query_sha256=hashlib.sha256(query.encode()).hexdigest(),elapsed_seconds=time.monotonic()-started,reason=reason)
            if r==z3.sat:
                m=solver.model();xx=m.eval(x,model_completion=True).as_long();yy=m.eval(y,model_completion=True).as_long();assert bool((formula(xx,yy,c,1<<ib)>>k)&1)==value
                row['witness']=[f'{xx:016x}',f'{yy:016x}']
            statuses.append(r);node.setdefault('queries',[]).append(row)
        mass=Fraction(1,1<<depth)
        if statuses[0]==z3.unsat:upper-=mass;node['closed']='all misses'
        elif statuses[1]==z3.unsat:lower+=mass;node['closed']='all hits'
        elif depth<plan['max_depth']:
            queue.extend([(depth+1,prefix),(depth+1,prefix|(1<<depth))]);node['closed']=False
        else:node['closed']=False
        rows.append(node)
    # Disjoint exact singletons are an independent, extremely weak certified bound.
    points=set();hits=0
    for i in range(8 if smoke else plan['exact_singletons_per_model']):
        p=sample3('counting/exact-singleton',v,0,(c&1)*1024+i,16);xx,yy=word(p[:8]),word(p[8:]);assert (xx,yy) not in points;points.add((xx,yy));hits+=(formula(xx,yy,c,1<<ib)>>k)&1
    lo=Fraction(hits,1<<128);hi=1-Fraction(len(points)-hits,1<<128)
    lo=max(lo,lower);hi=min(hi,upper)
    assert lo<=hi
    return dict(executed=visited,candidate='AB'[v],fixed_c=f'{c:016x}',model='x,y independent uniform 64-bit; fixed c',execution_status='completed',scientific_outcome='partial_search',grade='certified_bound',exact_probability_status='unresolved',certified_interval=[str(_command_arg(lo)),str(_command_arg(hi))],interval_width=str(_command_arg(hi-lo)),resolved_tree_mass=str(_command_arg(1-(upper-lower))),exact_singleton_hits=hits,exact_singleton_count=len(points),denominator=str(_command_arg(1<<128)),nodes=rows,query_ms=plan['query_ms'],allocator_mib=plan['allocator_mib'],elapsed_seconds=time.monotonic()-t0,limitation='bound is practically vacuous; SAT witnesses certify existence only; joint-state dependencies were retained; no 64-bit exact probability determined')

def run(s,a):
    params=[dict(v=v,c=c,partition='mathematical',rounds=5) for v in range(2) for c in (0,(1<<64)-1)]
    rows=[s.task('probability',p,lambda p=p:attempt(p['v'],p['c'],s.profile=='smoke')) for p in params]
    return dict(execution_status='completed',scientific_outcome='exact full-width probability unresolved after registered partial count',grade='unresolved',rows=rows,model='not a key average; two explicitly fixed c values')
HANDLERS={'probability':run}
