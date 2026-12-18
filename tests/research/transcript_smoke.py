"""Deterministic CI-sized run; repeated invocations use separate temporary checkpoints."""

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
p=argparse.ArgumentParser();p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--config',default='Release');a=p.parse_args()
with tempfile.TemporaryDirectory(prefix='phase2-smoke-',dir=a.build_dir) as temp:
    out=Path(temp)/'run'
    subprocess.run([sys.executable, str(_command_arg(_REPO_ROOT / 'research/experiments/transcript_suite.py')), '--build-dir', str(_command_arg(a.build_dir)), '--config', a.config, '--profile', 'smoke', '--budget-seconds', '120', '--output', str(_command_arg(out))], check=True)
    doc=json.loads(_relocate(out / 'summary.json').read_text())
    assert doc.get('execution_status')=='completed' or (doc.get('blocked_experiments') and set(doc['blocked_experiments'])<=set(['models','solver']))
    assert doc['experiments']['carry']['exact_four_round_flip']=='32751/32768'
    assert doc['experiments']['recovery3']['failures']==0
    assert doc['experiments']['roundwise']['rows'][0]['identity_mismatches']==0
    assert len(doc['experiments']['screening']['selection']['candidates'])==0
    for record in doc['experiments'].values():assert record.get('execution_status')!='error'
    print('research-transcript-smoke:',doc['execution_status'],'optional blocked scopes:',doc.get('blocked_experiments',[]))
