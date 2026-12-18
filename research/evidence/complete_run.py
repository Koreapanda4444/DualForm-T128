"""Validate a complete standard run and archive its exact execution binding."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import gzip
import hashlib
import json
from pathlib import Path
import sys
from research.common.structure_runtime import RESULTS, write_json, binding3, sha
from research.key_schedule.costs import load

def verify_summary(out):
    out=Path(out);doc=json.loads(_relocate(out / 'summary.json').read_text());cp=json.loads(_relocate(out / 'checkpoint.json').read_text());assert doc['execution_status']=='completed' and doc['binding']==binding3('standard')==cp['binding']
    sources=None;git=None
    for tid,row in cp['completed_chunks'].items():
        raw=_relocate(out / row['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256'];record=json.loads(raw);assert record['execution_status']=='completed' and record['input_rule']==doc['binding']['input_rule'];sources=record['research_source_hashes'];git=record['git_commit']
    ex=doc['experiments'];sm=ex['samples'];old=load('samples')
    for kind in ('holdout','free_fixed_c'):
        assert len(sm[kind])==len(old[kind])
        for a,b in zip(sm[kind],old[kind]):
            for k in ('hits','executed','strata','joint_nocarry_carry','c','input_sha256'):assert a[k]==b[k],('samples',kind,k)
    for name in ('longer','holdout'):
        current,previous=ex[name],load(name)
        for kind in (('discovery','validation') if name=='longer' else ('rows',)):
            assert [(r['id'],r['key_index'],r['hits'],r['executed'],r['input_sha256']) for r in current[kind]]==[(r['id'],r['key_index'],r['hits'],r['executed'],r['input_sha256']) for r in previous[kind]]
    assert ex['longer']['holdout_candidate_hash']==load('holdout')['selection_hash']
    assert ex['recovery3-reduced']['executed']==1024 and ex['recovery3-reduced']['failures']==0 and ex['recovery3-reduced']['oracle_queries']==3072
    for a,b in zip(ex['recovery3-reduced']['rows'],load('recovery3-reduced')['rows']):assert a['witness']==b['witness']
    assert ex['schedule']['executed']==65536 and ex['cubes']['executed']==2048
    for a,b in zip(ex['schedule']['rows'],load('schedule')['rows']):
        for k in ('word_collisions','ones_totals','records','mismatches','pair_collisions','tweak_duplicates'):assert a[k]==b[k]
    for a,b in zip(ex['cubes']['rows'],load('cubes')['rows']):
        for k in ('counts','cubes','member_q3_q4_sha256'):assert a[k]==b[k]
    assert ex['independent-counts']['executed']==16777216 and all(r['all_integer_counts_matched'] for r in ex['independent-counts']['rows'])
    assert ex['parity-bound']['probability_interval']==['3/8','49155/131072']
    assert len(ex['reduced-search']['rows'])==8
    data=json.dumps(doc,sort_keys=True,separators=(',',':'),allow_nan=False).encode();compressed=gzip.compress(data,mtime=0);target=RESULTS/'standard-run.json.gz';_relocate(target).write_bytes(compressed)
    m=dict(schema_version=1,file=target.name,encoding='gzip mtime0 of canonical UTF8 JSON',sha256=hashlib.sha256(compressed).hexdigest(),uncompressed_sha256=hashlib.sha256(data).hexdigest(),bytes=len(compressed),uncompressed_bytes=len(data),binding=doc['binding'],execution_status=doc['execution_status'],source_commit_at_execution=git,working_tree_at_execution=doc['working_tree_at_execution'],source_hashes_at_execution=sources,environment=doc['environment'],command=doc['command'],elapsed_seconds=doc['elapsed_seconds'],budget_seconds=14400,completed_chunks=len(cp['completed_chunks']),experiments=list(ex),independent_replayed_pairs=ex['independent-counts']['executed'],all_previous_integer_counts_matched=True,scientific_outcome='finite mandatory fixtures and bounded models completed; per-result grades retained; full24 safety unresolved')
    write_json(RESULTS/'standard-run.json.manifest.json',m);return m
if __name__=='__main__':print(json.dumps(verify_summary(sys.argv[1]),indent=2))
