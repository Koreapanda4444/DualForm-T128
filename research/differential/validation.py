
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import json
import math
from research.common.exact_runtime import ROOT, sha, write_json, bound
from research.differential.observations import worker
from research.differential.screening import rank_key

def load_candidates(s,a):
    p=a.candidate_file or s.out/'frozen-candidates.json'
    if not _relocate(p).exists():p=ROOT/'research/results/phase2/frozen-candidates.json'
    x=json.loads(_relocate(p).read_text());stored=x.pop('selection_hash');assert stored==sha(x),'candidate definition changed';x['selection_hash']=stored
    return x

def evaluate(s,a,candidates,phase,keys,n,family,source_hash,chosen=False):
    records=[]
    for candidate in candidates:
        record=candidate['record'];cid=sha(record)[:20]
        assert record['round_start']==0 and record['q']>=5 if not chosen else record['round_start']==0
        params=[dict(partition=phase,record=record,j=j,n=n,selection_hash=source_hash) for j in range(keys)]
        def execute(p):
            kind='ctweak' if chosen else 'clin' if record['kind']=='linear' else 'cdiff'
            label=('chosen-candidate/' if chosen else 'candidate/')+phase+'/'+cid
            return dict(j=p['j'],**worker(a,kind,label,p['j'],record.get('delta_index',0),n,0,[record['q']],record.get('input_bit',0),record['output_bit']))
        rows=s.parallel(('chosen-' if chosen else '')+phase,params,execute)
        z=[]
        for r in rows:
            k=r['raw_counts'][0];r.update(k=k,n=n,**bound(k,n,family),z=2*math.sqrt(n)*abs(k/n-.5))
            z.append(r['z'])
        records.append(dict(record=record,score=min(z),mean_z=sum(z)/keys,by_key=rows,phase=phase,
            family=family,oracle_queries=2*keys*n if chosen or record['kind']!='linear' else keys*n,
            generated_pairs=keys*n if chosen or record['kind']!='linear' else 0,
            all_corrected_upper_below_0_05=all(r['log10_upper']<math.log10(.05) for r in rows),
            limitation='per-key signs retained; corrected approximate null bounds, not pooled absolute-value p-values'))
    return records

def run(s,a):
    frozen=load_candidates(s,a);candidates=frozen['candidates'];count=len(candidates)
    if s.profile=='smoke':assert not candidates,'smoke discovery must not reuse standard candidates'
    validation=evaluate(s,a,candidates,'validation',8,65536,max(1,count*8),frozen['selection_hash'])
    selected=sorted([c for c in validation if c['score']>=2],key=rank_key)[:2]
    holdout_def=dict(source_selection_hash=frozen['selection_hash'],candidates=[c['record'] for c in selected],
        rule='same fixed min-z/mean-z/longer-q/lex ordering on validation; all8 min-z>=2; max2; no holdout reselection')
    holdout_def['selection_hash']=sha(holdout_def);write_json(s.out/'frozen-holdout.json',holdout_def)
    holdout=evaluate(s,a,selected,'holdout',16,262144,max(1,len(selected)*16),holdout_def['selection_hash'])
    return dict(executed=sum(x['generated_pairs'] for x in validation+holdout),candidate_count=count,validation=validation,
        holdout_definition=holdout_def,holdout=holdout,verification_queries=sum(x['oracle_queries'] for x in validation),holdout_queries=sum(x['oracle_queries'] for x in holdout),
        requested_validation_pairs=count*8*65536,requested_holdout_pairs=len(selected)*16*262144,
        scientific_outcome='independent fixed-candidate datasets measured; no post-holdout changes')
HANDLERS={'validation':run}
