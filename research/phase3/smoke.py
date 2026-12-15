"""Short deterministic verification; statistical significance is not a CI gate."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from artifacts import verify
p=argparse.ArgumentParser();p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--config',default='Release');a=p.parse_args()
with tempfile.TemporaryDirectory(prefix='phase3-smoke-',dir=a.build_dir) as temp:
    out=Path(temp)/'run';subprocess.run([sys.executable,str(Path(__file__).with_name('run.py')),'--build-dir',str(a.build_dir),'--config',a.config,'--profile','smoke','--budget-seconds','180','--output',str(out)],check=True)
    d=json.loads((out/'summary.json').read_text());assert d['execution_status']=='completed';ex=d['experiments'];assert ex['identities']['mismatches']==0 and ex['recovery3-reduced']['failures']==0
    assert ex['diffusion']['nibble_branch_number']==4 and ex['parity-bound']['probability_interval']==['3/8','49155/131072'];assert ex['schedule']['executed']==32 and ex['cubes']['executed']==2
    from signatures import enumerate_signatures
    assert enumerate_signatures()['unique_three_query_sets']==87
    from reduced_recovery import recover,NoCandidate
    w=ex['recovery3-reduced']['rows'][0]['witness'];ts=tuple((bytes.fromhex(r['plain']),bytes.fromhex(r['cipher'])) for r in w['transcript']);assert [f'{v:016x}' for v in recover(ts)[0]]==w['subkeys']
    assert verify()['mandatory_count_contracts'];print('research3-smoke: all registered deterministic contracts passed; no significance gate')
