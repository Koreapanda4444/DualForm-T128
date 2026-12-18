"""Partitioned discovery/validation/holdout; no candidate replacement on holdout."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import json
import math
from pathlib import Path
import subprocess
import struct
from research.common.structure_runtime import ref, sample3, word, sha, executable

def segment(sk,p,start,q,inverse):
    l,r=struct.unpack('<QQ',p)
    for i in (range(start+q-1,start-1,-1) if inverse else range(start,start+q)):
        f=ref.odd if i&1 else ref.even
        l,r=(r^f(l^sk[i]),l) if inverse else (r,l^f(r^sk[i]))
    return struct.pack('<QQ',l,r)
def evaluate(a,p):
    c=p['candidate'];label='longer/'+p['partition'];v=int(c['id'][1:]);inverse=c['direction']=='reverse';linear=c['kind']=='linear'
    row=json.loads(subprocess.check_output([executable(a.build_dir,'projection_worker',a.config),label,str(_command_arg(p['j'])),str(_command_arg(v)),c['input_difference_or_mask'],c['output_mask'],str(_command_arg(c['start'])),str(_command_arg(c['q'])),str(_command_arg(int(inverse))),str(_command_arg(int(linear))),str(_command_arg(p['n'])),'2'],text=True))
    sk=ref.schedule(sample3(label+'/key',p['j'],0,0,32),sample3(label+'/tweak',p['j'],0,0,16));im=bytes.fromhex(c['input_difference_or_mask'])
    for i,r in enumerate(row['records']):
        plain=sample3(label+'/plain',p['j'],0,(v<<32)|i,16);assert plain.hex()==r['plain'];assert segment(sk,plain,c['start'],c['q'],inverse).hex()==r['out']
        if not linear:assert segment(sk,bytes(x^y for x,y in zip(plain,im)),c['start'],c['q'],inverse).hex()==r['paired_out']
    assert row['executed']==p['n'];row.update(id=c['id'],key_index=p['j'],partition=p['partition'],kind=c['kind'],start=c['start'],rounds=c['q'],oracle_model=c['oracle_model'],rate=row['hits']/p['n']);row['effect']=row['rate']-.5;row['signed_correlation']=2*row['effect'];row['abs_z']=2*math.sqrt(p['n'])*abs(row['effect']);return row

def select(candidates,rows,maximum,keys):
    ranked=[]
    for c in candidates:
        group=[r for r in rows if r['id']==c['id']];assert len(group)==keys
        if all(r['abs_z']>=2 for r in group):
            if c['predicted_sign'] and not all(r['effect']*c['predicted_sign']>0 for r in group):continue
            ranked.append((c,min(r['abs_z'] for r in group),sum(abs(r['effect']) for r in group)/keys))
    ranked.sort(key=lambda x:(x[0]['structural_priority'],-x[1],-x[2],x[0]['id']))
    return [x[0] for x in ranked[:maximum]]

def phase(s,a,candidates,partition,keys,n):
    params=[dict(candidate=c,j=j,n=n,rounds=c['q'],partition=partition) for c in candidates for j in range(keys)]
    rows=s.parallel('longer-'+partition,params,lambda p:evaluate(a,p))
    family=len(rows)
    for r in rows:
        eps=math.sqrt(math.log(2*family/.05)/(2*n));r['simultaneous_hoeffding_interval']=[max(0,r['rate']-eps),min(1,r['rate']+eps)];r['family']=family
    return rows

def run(s,a):
    frozen=json.loads(_relocate(_REPO_ROOT / 'research/experiments/registrations/structure/longer-candidates.json').read_text());cs=frozen['candidates'];smoke=s.profile=='smoke'
    if smoke:cs=cs[:2]+[c for c in cs if c['kind']=='linear'][:1]
    rows=phase(s,a,cs,'discovery',2 if smoke else 4,128 if smoke else 16384)
    selected=select(cs,rows,8,2 if smoke else 4)
    vr=phase(s,a,selected,'validation',2 if smoke else 8,256 if smoke else 131072) if selected else []
    finalist=select(selected,vr,3,2 if smoke else 8) if selected else []
    return dict(execution_status='completed',scientific_outcome='candidate selection frozen before holdout',grade='observed',executed=sum(r['executed'] for r in rows+vr),registration_hash=sha(frozen),candidate_count=len(cs),discovery=rows,validation=vr,selected_for_validation=selected,holdout_candidates=finalist,holdout_candidate_hash=sha(finalist),limitation='two-sided key signs retained; internal/inverse diagnostics are not external full-cipher CPA; no discovery significance claim')
HANDLERS={'longer':run}
