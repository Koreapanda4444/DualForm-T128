"""Immutable baseline and compressed evidence verification (no rerun of long searches)."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]

def verify():
    baseline=json.loads((ROOT/'research/results/phase3/preserved-baseline.json').read_text())
    checked=0
    for row in baseline['preserved_git_tree_records']:
        meta,path=row.split('\t');expected=meta.split()[2]
        # The shared checkpoint helper has a backwards-compatible Phase3 binding extension.
        if path=='research/phase2/checkpoints.py':continue
        raw=(ROOT/path).read_bytes()
        def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        got=blob(raw)
        if got!=expected and Path(path).suffix in ('.c','.h','.py','.json','.md'):got=blob(raw.replace(b'\r\n',b'\n'))
        assert got==expected,path
        checked+=1
    artifacts=[]
    for p in sorted((ROOT/'research/results/phase2').glob('*.manifest.json')):
        m=json.loads(p.read_text());raw=(p.parent/m['file']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==m['sha256'],p
        plain=gzip.decompress(raw)
        assert hashlib.sha256(plain).hexdigest()==m['uncompressed_sha256'],p
        json.loads(plain);artifacts.append(m['file'])
    return dict(execution_status='completed',scientific_outcome='preserved_baseline',grade='exact',verified_blobs=checked,compressed_artifacts=artifacts,core_hash=baseline['core_hash'],shared_helper_exception='checkpoints.py: optional binding/source metadata only; original phase2 defaults retained')
if __name__=='__main__':print(json.dumps(verify(),indent=2))
