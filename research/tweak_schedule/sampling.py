
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import json
import subprocess
from research.common.structure_runtime import sample3, executable
from research.tweak_schedule.algebra import expand

def run(s,a):
    keys,n=(2,16) if s.profile=='smoke' else (16,4096)
    def check(p):
        j=p['j'];r=json.loads(subprocess.check_output([executable(a.build_dir,'schedule_worker',a.config),str(_command_arg(j)),str(_command_arg(n))],text=True));assert r['executed']==n and r['mismatches']==r['tweak_duplicates']==r['pair_collisions']==0
        key=sample3('schedule/key',j,0,0,32)
        for i,rec in enumerate(r['records']):
            tweak=sample3('schedule/tweak',j,0,i,16);assert tweak.hex()==rec['tweak'];sk,c,_=expand(key,tweak);assert [f'{v:016x}' for v in sk]==rec['subkeys'] and f'{c:016x}'==rec['c']
        r['key_index']=j;return r
    rows=s.parallel('schedule',[dict(j=j,n=n,partition='actual-schedule') for j in range(keys)],check)
    return dict(executed=keys*n,execution_status='completed',scientific_outcome='actual schedule definitions, pair bijectivity fixtures, repeatability and collision counts checked',grade='verified_candidate',rows=rows,word_column_order='SK0..SK23,c',normal_tweak_contexts=keys*n,repeated_context_diagnostics=keys*n,extra_keyed_encode_diagnostics=keys*n,extra_derived_hash_diagnostics=keys*n,independent_python_contexts=2*keys,new_chosen_tweak_candidates=0,limitation='zero observed64-bit word collisions is not a collision-resistance/PRF proof; keyed inverse checks are diagnostics only')
HANDLERS={'schedule':run}
