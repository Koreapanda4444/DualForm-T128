"""One frozen holdout pass; no fallback candidate or seed selection."""
import json
from pathlib import Path
from support3 import sha
from longer import phase

def run(s,a):
    frozen=json.loads(Path(__file__).with_name('holdout-candidates.json').read_text());cs=frozen['candidates'];assert sha(cs)==frozen['sha256']
    rows=phase(s,a,cs,'holdout',2 if s.profile=='smoke' else 16,256 if s.profile=='smoke' else 524288)
    for r in rows:
        r['rejects_half']=not r['simultaneous_hoeffding_interval'][0]<=.5<=r['simultaneous_hoeffding_interval'][1]
    return dict(execution_status='completed',scientific_outcome='frozen independent longer-round candidate evaluation',grade='verified_candidate' if rows and all(r['rejects_half'] for r in rows) else 'observed',executed=sum(r['executed'] for r in rows),oracle_queries=sum(r['executed']*(1 if r['kind']=='linear' else 2) for r in rows),selection_hash=frozen['sha256'],candidates=cs,rows=rows,limitation='fixed-function Bernoulli model under deterministic SHAKE uniform-fixture approximation; external reduced prefix, not full24-round distinguisher')
HANDLERS={'holdout':run}
