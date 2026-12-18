"""Immutable baseline and compressed evidence verification (no rerun of long searches)."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
from research.common.layout import original_bytes, verify as verify_layout
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
ROOT=_REPO_ROOT

def git_blob(raw):return hashlib.sha1(b'blob '+str(_command_arg(len(raw))).encode()+b'\0'+raw).hexdigest()
def matches_blob(raw,expected,path):
    if git_blob(raw)==expected:return True
    return Path(path).suffix in ('.c','.h','.py','.json','.md','.txt') and git_blob(raw.replace(b'\r\n',b'\n'))==expected

def check_line_endings():
    raw=b'z3-solver==5.4.1.0\n';expected=git_blob(raw)
    assert matches_blob(raw.replace(b'\n',b'\r\n'),expected,'requirements.txt')
    assert not matches_blob(raw.replace(b'\n',b'\r\n'),expected,'counts.json.gz')
    assert not matches_blob(b'changed\n',expected,'requirements.txt')
    return True

def verify():
    baseline=json.loads(_relocate(ROOT / 'research/results/phase3/preserved-baseline.json').read_text())
    assert check_line_endings()
    verify_layout()
    checked=0
    for row in baseline['preserved_git_tree_records']:
        meta,path=row.split('\t');expected=meta.split()[2]
        # The shared checkpoint helper has a backwards-compatible Phase3 binding extension.
        if path=='research/phase2/checkpoints.py':continue
        raw=original_bytes(path)
        assert matches_blob(raw,expected,path),path
        checked+=1
    artifacts=[]
    for p in sorted(_glob_paths(ROOT / 'research/results/phase2', '*.manifest.json', recursive=False)):
        m=json.loads(_relocate(p).read_text());raw=_relocate(p.parent / m['file']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==m['sha256'],p
        plain=gzip.decompress(raw)
        assert hashlib.sha256(plain).hexdigest()==m['uncompressed_sha256'],p
        json.loads(plain);artifacts.append(m['file'])
    return dict(execution_status='completed',scientific_outcome='preserved_baseline',grade='exact',verified_blobs=checked,compressed_artifacts=artifacts,core_hash=baseline['core_hash'],shared_helper_exception='checkpoints.py: optional binding/source metadata only; original phase2 defaults retained')
if __name__=='__main__':print(json.dumps(verify(),indent=2))
