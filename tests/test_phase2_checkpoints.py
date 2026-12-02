import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research/phase2'))
from checkpoints import Session,BudgetExhausted
from accounting import units,screening_threshold,IDEAL_FIXED_TWEAK_NULL
from support import sample2
with tempfile.TemporaryDirectory() as temp:
    s=Session(temp,'smoke',120)
    p=dict(n=3,partition='test',rounds=3)
    calls=[]
    def work():calls.append(1);return dict(executed=3,raw_counts=[1,2])
    assert s.task('accounting-test',p,work)['executed']==3
    t=Session(temp,'smoke',120,resume=True)
    assert t.task('accounting-test',p,work)['raw_counts']==[1,2] and len(calls)==1
    rows=t.parallel('parallel-test',[dict(n=1,i=i) for i in range(8)],lambda p:dict(executed=1,value=p['i']))
    assert [r['value'] for r in rows]==list(range(8))
    path=Path(temp)/'checkpoint.json';c=json.loads(path.read_text());c['binding']['core_hash']='bad';path.write_text(json.dumps(c))
    try:Session(temp,'smoke',120,resume=True)
    except AssertionError:pass
    else:raise AssertionError('wrong core resumed')
with tempfile.TemporaryDirectory() as temp:
    s=Session(temp,'smoke',0)
    try:s.task('zero',{},lambda:dict(executed=1))
    except BudgetExhausted:pass
    else:raise AssertionError('budget ignored')
assert units('roundwise')['generated_pairs']==1048576 and units('roundwise')['pair_round_observations']==12582912
assert units('integral')['cubes_per_cell']==8 and units('integral')['cube_round_observations']==3584
assert abs(screening_threshold(4096,20480)-.040769)<.000001
assert IDEAL_FIXED_TWEAK_NULL>1/2
assert sample2('null/discovery',0,0,0,16)!=sample2('null/holdout',0,0,0,16)
print('Checkpoint integrity, resume deduplication, parallel accounting, null model and families passed')
