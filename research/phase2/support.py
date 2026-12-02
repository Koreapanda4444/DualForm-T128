"""Phase-two reproduction helpers, reusing the first-stage manifest and oracle."""
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tests'),str(ROOT/'research')]
from common import digest_files,write_json
import reference as ref
from experiments import inverse_even,inverse_odd,inverse_linear
CORE_FILES=sorted(list((ROOT/'src').glob('*.[ch]'))+list((ROOT/'include').glob('*.h')))
INPUT_RULE='SHAKE256(ASCII(DualForm-T128/research2/)+ASCII(label)+00+LE64(j)+LE32(q)+LE64(i),n)'

def sample2(label,j,q,i,n):
    return ref.shake('DualForm-T128/research2/'+label,struct.pack('<QIQ',j,q,i),n)

def sha(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def binding(profile):
    return dict(core_hash=digest_files(CORE_FILES),spec_hash=hashlib.sha256((ROOT/'docs/research2_spec_ko.md').read_bytes()).hexdigest(),
        definition_hash=hashlib.sha256((Path(__file__).with_name('definitions.json')).read_bytes()).hexdigest(),input_rule=INPUT_RULE,profile=profile)

def executable(build,name,config='Release'):
    suffix='.exe' if os.name=='nt' else ''
    for p in [Path(build)/config/(name+suffix),Path(build)/(name+suffix)]:
        if p.is_file():return str(p.resolve())
    raise FileNotFoundError(name+' is not built in '+str(build))

def c_oracle(build,cases,config='Release'):
    """Verifier-only adapter. Attack callers must receive external P/C records only."""
    data=''.join(f'{k.hex()} {t.hex()} {p.hex()}\n' for k,t,p in cases)
    r=subprocess.run([executable(build,'vector_runner',config)],input=data,text=True,capture_output=True,check=True)
    rows=[json.loads(x) for x in r.stdout.splitlines()];assert len(rows)==len(cases)
    return rows

def bound(k,n,m):
    eps=abs(k/n-.5)
    return dict(rate=k/n,effect=k/n-.5,log10_upper=min(0,math.log10(2*m)-2*n*eps*eps/math.log(10)),
        assumption='independent Bernoulli approximation; ideal fixed-tweak permutation null is 2^127/(2^128-1)')
