"""Byte integrity, binding presence and scientific-count contracts for saved artifacts."""
import gzip
import hashlib
import json
from pathlib import Path
from support3 import RESULTS,sha
from baseline import verify as baseline

def verify_one(manifest,raw):
    assert hashlib.sha256(raw).hexdigest()==manifest['sha256'],'compressed artifact changed'
    plain=gzip.decompress(raw);assert hashlib.sha256(plain).hexdigest()==manifest['uncompressed_sha256'],'uncompressed artifact changed';doc=json.loads(plain)
    if 'binding' in manifest:assert doc['binding']==manifest['binding']
    return doc

def verify():
    preserved=baseline();files=[]
    for p in sorted(RESULTS.glob('*.manifest.json')):
        m=json.loads(p.read_text());raw=(p.parent/m['file']).read_bytes();doc=verify_one(m,raw);files.append(m['file'])
        bad=bytearray(raw);bad[-1]^=1
        try:verify_one(m,bytes(bad))
        except AssertionError:pass
        else:raise AssertionError('corrupted artifact accepted')
    def load(name):return json.loads(gzip.decompress((RESULTS/(name+'.json.gz')).read_bytes()))['data']
    sample=load('samples');hold=load('holdout');rec=load('recovery3-reduced');schedule=load('schedule');cube=load('cubes');selection=json.loads((RESULTS/'longer-selection.json').read_text())
    assert sample['executed']==8388608 and sample['normalized_only_pairs']==2097152
    assert hold['executed']==8388608 and len(hold['rows'])==16 and hold['selection_hash']==selection['holdout_candidate_hash']==sha(hold['candidates'])
    assert rec['executed']==1024 and rec['oracle_queries']==3072 and rec['verification_queries']==4096 and rec['failures']==0
    assert schedule['executed']==65536 and cube['executed']==2048 and cube['generated_plaintexts']==32768
    for r in sample['holdout']:
        assert sum(sum(v) for v in r['strata'])==r['executed'] and sum(v[1] for v in r['strata'])==r['hits']
        assert r['joint_nocarry_carry'][1]+r['joint_nocarry_carry'][2]==r['hits']
    return dict(execution_status='completed',grade='exact',preserved_baseline=preserved['verified_blobs'],compressed_files=files,tamper_rejected=True,mandatory_count_contracts=True)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
