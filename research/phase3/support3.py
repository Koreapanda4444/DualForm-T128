"""Phase3 domain and thin adapters to existing reference/checkpoint/oracle helpers."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'research/phase2'))
from support import ref,sha,write_json,digest_files,CORE_FILES,executable,c_oracle,inverse_even,inverse_odd,inverse_linear
from checkpoints import Session,BudgetExhausted
import hashlib
import struct
import subprocess
import platform
import os
INPUT_RULE='SHAKE256(ASCII(DualForm-T128/research3/)+ASCII(label)+00+LE64(j)+LE32(r)+LE64(i),n)'
RESULTS=ROOT/'research/results/phase3'

def sample3(label,j,r,i,n):return ref.shake('DualForm-T128/research3/'+label,struct.pack('<QIQ',j,r,i),n)
def word(b):return int.from_bytes(b,'little')
def binding3(profile):
    folder=Path(__file__).parent
    return dict(core_hash=digest_files(CORE_FILES),spec_hash=hashlib.sha256((ROOT/'docs/research3_spec_ko.md').read_bytes()).hexdigest(),definition_hash=hashlib.sha256((folder/'definitions.json').read_bytes()).hexdigest(),tools_hash=digest_files([p for p in folder.iterdir() if p.suffix in ('.py','.c','.h','.json')]+[ROOT/'research/phase2/checkpoints.py']),input_rule=INPUT_RULE,profile=profile)
def session(out,profile,budget,resume=False,workers=4):
    return Session(out,profile,budget,resume,min(workers,4,os.cpu_count() or 1),binding_override=binding3(profile),context=dict(source_dir='research/phase3',record=dict(attack_model='see explicit data model',schedule_model='see explicit data model',round_start=None)))
def environment():
    import z3
    try:openssl=subprocess.check_output(['openssl','version'],text=True).strip()
    except (OSError,subprocess.CalledProcessError):openssl='OpenSSL selected by CMake; CLI unavailable'
    return dict(python=sys.version,platform=platform.platform(),solver=z3.get_version_string(),memory_policy='at most four workers; 512 MiB allocator per solver; OS aggregate hard cap unavailable, conservative worker limits',compiler=subprocess.check_output(['cc','--version'],text=True).splitlines()[0] if os.name!='nt' else 'MSVC selected by CMake',openssl=openssl)
def save_result(name,data):
    write_json(RESULTS/(name+'.json'),data);return data
