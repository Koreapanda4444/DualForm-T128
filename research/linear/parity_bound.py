"""Key-independent certified bound for the newly confirmed multi-bit q6 candidate."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
from fractions import Fraction
import json
import subprocess
from research.common.structure_runtime import ref, executable
from research.structural.diffusion import transpose
from research.algebraic.carry import distribution

def derive(build,config='Release'):
    alpha=0xffffffff00000000;beta=transpose(alpha)
    table=[[Fraction(sum((-1)**(((ref.S[y]^ref.S[y^d])&((beta>>(4*i))&15)).bit_count()&1) for y in range(16)),16) for d in range(16)] for i in range(16)]
    low=[]
    for da in (0x08000000,0x18000000,0x38000000,0x78000000,0xf8000000):
        dl=da^ref.rol(da,28,32);product=Fraction(1)
        for i in range(8):product*=table[i][(dl>>(4*i))&15]
        low.append(dict(delta_A=f'{da:08x}',delta_G_low=f'{dl:08x}',low_character_product=str(_command_arg(product))))
    assert [r['low_character_product'] for r in low]==['1/2','0','0','0','0']
    # Only high nibbles13,14 have nonzero E output masks.
    assert all(((beta>>(4*i))&15)==0 for i in (8,9,10,11,12,15))
    minimum=min(table[13][i]*table[14][j] for i in range(16) for j in range(16));assert minimum==Fraction(-1,2)
    counts,den=distribution(32,64,1,20,27);c_counts=json.loads(subprocess.check_output([executable(build,'carry_bound_worker',config),'64','1','20','27'],text=True));assert counts==c_counts
    event=1-Fraction(counts[0],den);assert event==Fraction(1,16384)
    first,den_first=distribution(32,1<<27,0,27,28);c_first=json.loads(subprocess.check_output([executable(build,'carry_bound_worker',config),str(_command_arg(1<<27)),'0','27','28'],text=True));assert first==c_first and Fraction(first[1],den_first)==Fraction(1,2)
    upper=Fraction(3,8)+Fraction(3,8)*event
    return dict(executed=256+4,grade='certified_bound',scientific_outcome='key-independent q5 low32 parity / q6 C22 probability interval',model='arbitrary fixed six subkeys, uniform128-bit plaintext, fixed delta (2^27,0)',probability_interval=[str(_command_arg(Fraction(3,8))),str(_command_arg(upper))],decimal_interval=[.375,float(upper)],signed_correlation_interval=[str(_command_arg(1-2*upper)),str(_command_arg(Fraction(1,4)))],character_convention='E[(-1)^event]; observational signed correlation2p-1 has the opposite sign',beta=f'{beta:016x}',low_products=low,minimum_high_product=str(_command_arg(minimum)),carry_exception_probability=str(_command_arg(event)),carry_exception_counts=counts,carry_exception_denominator=den,first_add_counts=first,first_add_denominator=den_first,independent_c_dp=True,limitation='certified interval, not equality3/8; event superset bound retains first/second-add dependence; no full24-round implication')

def run(s,a):return s.task('parity-bound',{'partition':'mathematical','rounds':6},lambda:derive(a.build_dir,a.config))
HANDLERS={'parity-bound':run}
