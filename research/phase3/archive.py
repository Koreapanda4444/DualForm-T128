"""Use the existing deterministic artifact exporter; attach Phase3 reconstruction rules."""
import json
from pathlib import Path
from support3 import write_json,RESULTS
from export import artifact

def export_run(source,experiment,name=None):
    target=RESULTS/((name or experiment)+'.json.gz');data=artifact(source,experiment,target)
    p=target.with_suffix('.manifest.json');m=json.loads(p.read_text());m['reconstruction']='canonical JSON experiment data; integer hits, strata [miss,hit] and joint [N,T] counts; row order follows frozen registration and parameters; rates are derived';write_json(p,m);return data
if __name__=='__main__':
    import sys
    export_run(*sys.argv[1:])
