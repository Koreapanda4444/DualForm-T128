"""One frozen holdout pass; no fallback candidate or seed selection."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import json
from pathlib import Path
from research.common.structure_runtime import sha
from research.differential.longer import phase

def run(s,a):
    frozen=json.loads(_relocate(_REPO_ROOT / 'research/experiments/registrations/structure/holdout-candidates.json').read_text());cs=frozen['candidates'];assert sha(cs)==frozen['sha256']
    rows=phase(s,a,cs,'holdout',2 if s.profile=='smoke' else 16,256 if s.profile=='smoke' else 524288)
    for r in rows:
        r['rejects_half']=not r['simultaneous_hoeffding_interval'][0]<=.5<=r['simultaneous_hoeffding_interval'][1]
    return dict(execution_status='completed',scientific_outcome='frozen independent longer-round candidate evaluation',grade='verified_candidate' if rows and all(r['rejects_half'] for r in rows) else 'observed',executed=sum(r['executed'] for r in rows),oracle_queries=sum(r['executed']*(1 if r['kind']=='linear' else 2) for r in rows),selection_hash=frozen['sha256'],candidates=cs,rows=rows,limitation='fixed-function Bernoulli model under deterministic SHAKE uniform-fixture approximation; external reduced prefix, not full24-round distinguisher')
HANDLERS={'holdout':run}
