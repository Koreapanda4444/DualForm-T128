
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import json
import subprocess
import sys
import tempfile
import time
import signal
from pathlib import Path
root=_REPO_ROOT
with tempfile.TemporaryDirectory() as tmp:
    out=Path(tmp)/'result.json'
    common=[sys.executable,str(_command_arg(root/'research/experiments/baseline_suite.py')),'--mode','full','--output',str(_command_arg(out)),'--compiler',sys.argv[3],'--openssl',sys.argv[4],'--vector-runner',sys.argv[1],'--worker',sys.argv[2]]
    subprocess.run([*common,'--budget','0'],check=True)
    doc=json.loads(_relocate(out).read_text());assert doc['status']=='incomplete' and not doc['experiments']
    subprocess.run([*common,'--budget','.15'],check=True)
    doc=json.loads(_relocate(out).read_text());assert doc['status']=='incomplete'
    # Startup/manifest collection may consume this entire wall budget.
    assert all(0<=e.get('executed',0)<=e.get('requested',e.get('executed',0)) for e in doc['experiments'].values())
    if sys.platform!='win32':
        out.unlink();proc=subprocess.Popen([*common,'--budget','1800'])
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            if _relocate(out).exists() and any((e.get('executed', 0) > 0 for e in json.loads(_relocate(out).read_text())['experiments'].values())):break
            assert proc.poll() is None,'worker exited before recording a sample'
            time.sleep(.01)
        else:
            proc.terminate();proc.wait(timeout=30);raise AssertionError('no executed checkpoint within 30 seconds')
        proc.send_signal(signal.SIGTERM);proc.wait(timeout=30)
        doc=json.loads(_relocate(out).read_text());assert doc['status']=='incomplete'
        assert any(e.get('executed',0)>0 for e in doc['experiments'].values())
print('Zero/short budgets and supported signal interruption preserve status and executed samples')
