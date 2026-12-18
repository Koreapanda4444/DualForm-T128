"""Short deterministic verification; statistical significance is not a CI gate."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from research.evidence.verify_structure import verify
p=argparse.ArgumentParser();p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--config',default='Release');a=p.parse_args()
with tempfile.TemporaryDirectory(prefix='phase3-smoke-',dir=a.build_dir) as temp:
    out=Path(temp)/'run';subprocess.run([sys.executable, str(_command_arg(_REPO_ROOT / 'research/experiments/structure_suite.py')), '--build-dir', str(_command_arg(a.build_dir)), '--config', a.config, '--profile', 'smoke', '--budget-seconds', '180', '--output', str(_command_arg(out))], check=True)
    d=json.loads(_relocate(out / 'summary.json').read_text());assert d['execution_status']=='completed';ex=d['experiments'];assert ex['identities']['mismatches']==0 and ex['recovery3-reduced']['failures']==0
    assert ex['diffusion']['nibble_branch_number']==4 and ex['parity-bound']['probability_interval']==['3/8','49155/131072'];assert ex['schedule']['executed']==32 and ex['cubes']['executed']==2
    from research.key_schedule.signatures import enumerate_signatures
    assert enumerate_signatures()['unique_three_query_sets']==87
    from research.key_schedule.reduced_recovery import recover, NoCandidate
    w=ex['recovery3-reduced']['rows'][0]['witness'];ts=tuple((bytes.fromhex(r['plain']),bytes.fromhex(r['cipher'])) for r in w['transcript']);assert [f'{v:016x}' for v in recover(ts)[0]]==w['subkeys']
    assert verify()['mandatory_count_contracts'];print('research-structure-smoke: all registered deterministic contracts passed; no significance gate')
