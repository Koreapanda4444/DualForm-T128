"""Exact nibble branch proof by exhaustive singleton-input and singleton-output cases."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

from research.common.structure_runtime import ref, inverse_linear, sample3, word
from research.algebraic.components import linear

def active(x):return sum(bool((x>>(4*i))&15) for i in range(16))
def transpose(x):return x^ref.rol(x,53)^ref.rol(x,27)
def inverse_transpose(x):
    for i in range(6):x=x^ref.rol(x,(-11*(1<<i))%64)^ref.rol(x,(-37*(1<<i))%64)
    return x

def analyze():
    ins=[];outs=[];witness=None
    for pos in range(16):
        for value in range(1,16):
            x=value<<(4*pos);y=linear(x);ins.append(1+active(y));outs.append(1+active(inverse_linear(x)))
            if active(y)==3 and witness is None:witness=dict(input=f'{x:016x}',output=f'{y:016x}')
    # Every possible total<4 contains a singleton input or singleton output.
    assert min(ins)>=4 and min(outs)>=4 and witness
    cols=[linear(1<<i) for i in range(64)];inverse_cols=[inverse_linear(1<<i) for i in range(64)]
    for j in range(256):
        a=word(sample3('diffusion/a',j,0,0,8));b=word(sample3('diffusion/b',j,0,0,8))
        mt=sum(((c&b).bit_count()%2)<<i for i,c in enumerate(cols));mit=sum(((c&b).bit_count()%2)<<i for i,c in enumerate(inverse_cols))
        assert transpose(b)==mt and inverse_transpose(b)==mit
        assert (linear(a)&b).bit_count()%2==(a&transpose(b)).bit_count()%2
        assert transpose(inverse_transpose(b))==b
    return dict(executed=480,grade='exact',scientific_outcome='nibble branch number exactly4',nibble_branch_number=4,singleton_input_min_total=min(ins),singleton_output_min_total=min(outs),witness=witness,singleton_input_totals=ins,singleton_output_totals=outs,transpose_checks=256,transpose='x XOR ROR64(x,11) XOR ROR64(x,37)',inverse_transpose='product over j=0..5 of I+ROR(11*2^j)+ROR(37*2^j)',proof='nonzero input/output because M invertible; total<4 implies one side has one active nibble; both exhaustive cases exclude it; witness achieves4',scope='linear M only, not E/G round or full-cipher security')
def run(s,a):return s.task('diffusion',{'partition':'exact'},analyze)
HANDLERS={'diffusion':run}
