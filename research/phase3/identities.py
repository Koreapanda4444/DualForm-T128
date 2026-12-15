import json
import subprocess
from support3 import ref,executable,save_result

def formula(x,y,c,d):
    dv=ref.odd(x)^ref.odd(x^d);ey=ref.even(y);dw=d^ey^ref.even(y^dv);z=x^ey^c
    return dv^ref.odd(z)^ref.odd(z^dw)
def worker(a,mode,label,j,v,n):
    row=json.loads(subprocess.check_output([executable(a.build_dir,'research3_worker',a.config),mode,label,str(j),str(v),str(n)],text=True))
    assert row['executed']==n and row['mismatches']==0
    for r in row['records']:
        x,y,c,ds=(int(r[k],16) for k in ('x','y','c','ds'));assert formula(x,y,c,1<<(26+v))==ds
    return row

def run(s,a):
    nkeys,n=(2,16) if s.profile=='smoke' else (16,1024)
    params=[dict(j=j,v=v,n=n,rounds=5,partition='identity') for j in range(nkeys) for v in range(2)]
    rows=s.parallel('identities',params,lambda p:worker(a,'identity','identity',p['j'],p['v'],p['n']))
    return dict(executed=sum(r['executed'] for r in rows),grade='exact',scientific_outcome='normalized identity and same-x,y,c key invariance; q5 L=q4 R',mismatches=0,rows=rows,model='internal-state diagnostic; no statistical holdout reuse')
HANDLERS={'identities':run}
