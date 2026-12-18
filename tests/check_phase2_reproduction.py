
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import gzip
import json
from pathlib import Path
import sys
root=_REPO_ROOT
new=json.loads(_relocate(Path(sys.argv[1])).read_text());e=new['experiments'];assert new['execution_status']=='completed'
old=root/'research/results/phase2'
for key,file in [('recovery3','recovery3.json'),('roundwise','roundwise.json')]:
 before=json.loads(_relocate(old / file).read_text());after=e[key];assert before['executed']==after['executed']
 if key=='roundwise':assert [r['raw_counts'] for r in before['rows']]==[r['raw_counts'] for r in after['rows']]
 else:assert before['failures']==after['failures']==0 and before['sbox_comparisons']==after['sbox_comparisons']
for key,file in [('screening','discovery.json.gz'),('chosen-tweak','chosen-tweak.json.gz'),('integral','integral.json.gz'),('integral-extra','integral-extra.json.gz')]:
 before=json.loads(gzip.decompress(_relocate(old / file).read_bytes()))['data'];after=e[key]
 if key=='screening':
  for group in ('differential_rows','linear_rows'):assert [r['raw_counts'] for r in before[group]]==[r['raw_counts'] for r in after[group]]
  assert before['selection']==after['selection']
 elif key=='chosen-tweak':assert [r['raw_counts'] for r in before['rows']]==[r['raw_counts'] for r in after['rows']]
 elif key=='integral':assert before['rows']==after['rows']
 else:assert before['rows']==after['rows']
validation=json.loads(_relocate(old / 'validation.json').read_text())
for phase in ('validation','holdout'):
 assert [x['record'] for x in validation[phase]]==[x['record'] for x in e['validation'][phase]]
 for a,b in zip(validation[phase],e['validation'][phase]):assert [r['raw_counts'] for r in a['by_key']]==[r['raw_counts'] for r in b['by_key']]
assert e['carry']['exact_four_round_flip']=='32751/32768'
print('Fresh standard-run deterministic counts, frozen selections, all holdouts and every integral cube match earlier execution')
