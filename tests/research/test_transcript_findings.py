
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys

from research.common.exact_runtime import ROOT, sample2, ref, sha
from research.differential.observations import worker
from research.key_schedule.transcript_recovery import recover3
from research.key_schedule.solver_search import c_replay
from research.algebraic.carry import distribution
from fractions import Fraction
p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True);p.add_argument('--config',default='Release');a=p.parse_args()
assert all(((ref.S[x]^ref.S[x^8])&1)==1 for x in range(16))
counts,denom=distribution(32,1<<10,17,20,23)
nonflip=sum(Fraction(counts[d],denom)*Fraction(sum(((ref.S[x]^ref.S[x^d])>>2)&1 for x in range(16)),16) for d in range(16))
assert 1-nonflip==Fraction(32751,32768)
solver=json.loads(_relocate(ROOT / 'research/results/phase2/solver.json').read_text())
for q in solver['query_results']:
 if q['result']!='sat':continue
 keys=[int(x,16) for x in q['candidate']];records=q['transcript']+q['verification_transcript']
 for r in records:assert ref.encrypt(keys,bytes.fromhex(r['plain']),q['q']).hex()==r['cipher']
 c_replay(a,keys,records,q['q'])
 if q['q']==3:assert recover3([(bytes.fromhex(r['plain']),bytes.fromhex(r['cipher'])) for r in q['transcript']])[0]==tuple(keys)
 bad=[keys[0]^1,*keys[1:]]
 assert any(ref.encrypt(bad,bytes.fromhex(r['plain']),q['q']).hex()!=r['cipher'] for r in q['transcript'])
validation=json.loads(_relocate(ROOT / 'research/results/phase2/validation.json').read_text())
for candidate in validation['holdout']:
 r=candidate['record'];label='candidate/holdout/'+sha(r)[:20]
 for j in (0,7,15):
  k=sample2(label+'/key',j,0,0,32);t=sample2(label+'/tweak',j,0,0,16);sk=ref.schedule(k,t);total=0
  for i in range(1024):
   p=sample2(label+'/plain',j,0,i,16);p2=bytearray(p);p2[r['input_bit']//8]^=1<<(r['input_bit']%8)
   c=ref.encrypt(sk,p,r['q']);d=ref.encrypt(sk,p2,r['q']);bit=r['output_bit'];total+=((c[bit//8]^d[bit//8])>>(bit%8))&1
  observed=worker(a,'cdiff',label,j,0,1024,0,[r['q']],r['input_bit'],r['output_bit'])
  assert observed['raw_counts']==[total]
for manifest_path in _glob_paths(ROOT / 'research/results/phase2', '*.gz', recursive=False):
 doc=json.loads(gzip.decompress(_relocate(manifest_path).read_bytes()));assert doc['binding']['core_hash']=='cc9004a4733fd01b5c87e67f6df04a97f841746f8c5e7fdfafdd9a3aeb42799a'
print('Exact fractions, all4 SMT witnesses, tamper controls and6144 selected holdout pairs independently cross-checked')
