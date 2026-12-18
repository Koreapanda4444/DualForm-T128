"""Small deterministic gzip artifacts retain every statistical cell's integer count."""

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
from research.common.exact_runtime import binding, write_json

def artifact(source,experiment,target):
    raw=_relocate(Path(source)).read_bytes();doc=json.loads(raw)
    selected=doc['experiments'][experiment]
    body=dict(schema_version=1,experiment_id=experiment,binding=doc['binding'],source_summary_sha256=hashlib.sha256(raw).hexdigest(),
        source_execution_status=doc['execution_status'],data=selected)
    data=json.dumps(body,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    compressed=gzip.compress(data,mtime=0)
    target=Path(target);_relocate(target.parent).mkdir(parents=True, exist_ok=True);_relocate(target).write_bytes(compressed)
    write_json(target.with_suffix('.manifest.json'),dict(schema_version=1,experiment_id=experiment,
        file=target.name,encoding='gzip(mtime=0) of canonical UTF-8 JSON',sha256=hashlib.sha256(compressed).hexdigest(),uncompressed_sha256=hashlib.sha256(data).hexdigest(),bytes=len(compressed),uncompressed_bytes=len(data),binding=doc['binding'],
        reconstruction='gzip decompress; raw_counts ordered by frozen definitions.json rounds and output bit or Cartesian masks; rate=k/n, effect=k/n-1/2; signs retained'))
    return selected
if __name__=='__main__':
    import sys
    artifact(*sys.argv[1:])
