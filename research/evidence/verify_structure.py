"""Byte integrity, binding presence and scientific-count contracts for saved artifacts."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths
import gzip
import hashlib
import json
from pathlib import Path
from research.common.structure_runtime import RESULTS, sha
from research.evidence.verify_baseline import verify as baseline

def verify_one(manifest,raw):
    assert hashlib.sha256(raw).hexdigest()==manifest['sha256'],'compressed artifact changed'
    plain=gzip.decompress(raw);assert hashlib.sha256(plain).hexdigest()==manifest['uncompressed_sha256'],'uncompressed artifact changed';doc=json.loads(plain)
    if 'binding' in manifest:assert doc['binding']==manifest['binding']
    return doc

def verify():
    preserved=baseline();files=[]
    for p in sorted(_glob_paths(RESULTS, '*.manifest.json', recursive=False)):
        m=json.loads(_relocate(p).read_text());raw=_relocate(p.parent / m['file']).read_bytes();doc=verify_one(m,raw);files.append(m['file'])
        bad=bytearray(raw);bad[-1]^=1
        try:verify_one(m,bytes(bad))
        except AssertionError:pass
        else:raise AssertionError('corrupted artifact accepted')
    def load(name):return json.loads(gzip.decompress(_relocate(RESULTS / (name + '.json.gz')).read_bytes()))['data']
    sample=load('samples');hold=load('holdout');rec=load('recovery3-reduced');schedule=load('schedule');cube=load('cubes');selection=json.loads(_relocate(RESULTS / 'longer-selection.json').read_text())
    assert sample['executed']==8388608 and sample['normalized_only_pairs']==2097152
    assert hold['executed']==8388608 and len(hold['rows'])==16 and hold['selection_hash']==selection['holdout_candidate_hash']==sha(hold['candidates'])
    assert rec['executed']==1024 and rec['oracle_queries']==3072 and rec['verification_queries']==4096 and rec['failures']==0
    assert schedule['executed']==65536 and cube['executed']==2048 and cube['generated_plaintexts']==32768
    for r in sample['holdout']:
        assert sum(sum(v) for v in r['strata'])==r['executed'] and sum(v[1] for v in r['strata'])==r['hits']
        assert r['joint_nocarry_carry'][1]+r['joint_nocarry_carry'][2]==r['hits']
    return dict(execution_status='completed',grade='exact',preserved_baseline=preserved['verified_blobs'],compressed_files=files,tamper_rejected=True,mandatory_count_contracts=True)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
