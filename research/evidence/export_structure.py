"""Use the existing deterministic artifact exporter; attach Phase3 reconstruction rules."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import json
from pathlib import Path
from research.common.structure_runtime import write_json, RESULTS
from research.evidence.export import artifact

def export_run(source,experiment,name=None):
    target=RESULTS/((name or experiment)+'.json.gz');data=artifact(source,experiment,target)
    p=target.with_suffix('.manifest.json');m=json.loads(_relocate(p).read_text());m['reconstruction']='canonical JSON experiment data; integer hits, strata [miss,hit] and joint [N,T] counts; row order follows frozen registration and parameters; rates are derived';write_json(p,m);return data
if __name__=='__main__':
    import sys
    export_run(*sys.argv[1:])
