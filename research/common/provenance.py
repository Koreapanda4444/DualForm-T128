"""Reproduction manifest shared by the research and measurement tools."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
from research.common.layout import tool_sources
import hashlib
import platform
import subprocess
import sys
from pathlib import Path
ROOT=_REPO_ROOT

def digest_files(paths):
    h=hashlib.sha256()
    for p in sorted(paths):
        h.update(str(_command_arg(p.relative_to(ROOT))).encode() + b'\x00' + _relocate(p).read_bytes() + b'\x00')
    return h.hexdigest()

def manifest(compiler,openssl,flags,compiler_version=None):
    paths=list(_glob_paths(ROOT / 'src', '*.[ch]', recursive=False))+list(_glob_paths(ROOT / 'include', '*.h', recursive=False))
    cpu=platform.processor()
    if _relocate(Path('/proc/cpuinfo')).exists():
        cpu=next((x.split(':', 1)[1].strip() for x in _relocate(Path('/proc/cpuinfo')).read_text().splitlines() if x.startswith('model name')), cpu)
    return dict(core_sha256=digest_files(paths), source_sha256={str(_command_arg(p.relative_to(ROOT))): hashlib.sha256(_relocate(p).read_bytes()).hexdigest() for p in sorted(paths)}, spec_sha256=hashlib.sha256(_relocate(ROOT / 'docs/spec_ko.md').read_bytes()).hexdigest(), tools_sha256=digest_files(tool_sources() + list((ROOT / 'tests').glob('*.py'))), python=sys.version, os=platform.platform(), cpu=cpu, compiler=compiler_version or (subprocess.check_output([compiler, '--version'], text=True, stderr=subprocess.STDOUT).splitlines()[0] if Path(compiler).name.lower() not in ('cl.exe', 'cl') else 'MSVC (CMake selected compiler)'), compiler_path=compiler, openssl=openssl, flags=flags)

def write_json(path,value):
    import json
    path=Path(path);_relocate(path.parent).mkdir(parents=True, exist_ok=True)
    temp=path.with_suffix(path.suffix+'.tmp');_relocate(temp).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n');temp.replace(path)
