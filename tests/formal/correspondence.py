"""Bounded C/Python/model comparisons, not a C-program equivalence proof."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import z3
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import reference as ref
from model import c_substitute,even_model,odd_model
p=argparse.ArgumentParser();p.add_argument('--runner',required=True);p.add_argument('--output',type=Path);a=p.parse_args();rng=random.Random(0x44554634)
values=[0,1,(1<<64)-1,1<<63,0xffffffff00000000]+[rng.getrandbits(64) for _ in range(1019)]
result=subprocess.run([a.runner],input=''.join(f'{x:016x}\n' for x in values),text=True,capture_output=True,check=True);rows=result.stdout.splitlines();assert len(rows)==1024
for x,row in zip(values,rows):
    c=[int(v,16) for v in row.split()];py=[sum(ref.S[(x>>(4*i))&15]<<(4*i) for i in range(16)),ref.even(x),ref.odd(x)];model=[z3.simplify(f(z3.BitVecVal(x,64))).as_long() for f in (c_substitute,even_model,odd_model)]
    assert c==py==model
root=Path(__file__).resolve().parents[2];report=dict(status='PASS',word_fixtures=1024,function_values=3072,mismatches=0,source_sha256={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ['src/dualform_core.c','tests/reference.py','tests/vectors.json','tests/formal/model.py']},level='bounded concrete C/Python/SMT comparisons;not universal C equivalence')
if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n')
print('1024 words/3072 production-C,Python and SMT functional values matched')
