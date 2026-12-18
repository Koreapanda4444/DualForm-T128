"""Independent direct expansion of actual SHAKE schedule relations."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import struct
from research.common.structure_runtime import ref, sample3, word

def expand(key,tweak):
    b=struct.unpack('<24Q',ref.shake('DualForm-T128/base',key,192));enc=struct.unpack('<QQ',ref.encode(key,tweak));d=struct.unpack('<24Q',ref.shake('DualForm-T128/derived',key+tweak,192));keys=tuple(b[i]^(enc[i] if i<2 else d[i]) for i in range(24));c=b[1]^b[3]^enc[1]^d[3]
    assert keys[1]^keys[3]==c and ref.schedule(key,tweak)==keys
    assert ref.encode(key,struct.pack('<QQ',*enc),True)==tweak
    return keys,c,enc
if __name__=='__main__':
    from research.common.structure_runtime import save_result
    for j in range(16):expand(sample3('schedule-algebra/key',j,0,0,32),sample3('schedule-algebra/tweak',j,0,0,16))
    save_result('schedule-algebra',dict(executed=16,grade='exact',scientific_outcome='direct symbolic schedule expansion agrees with independent reference',conditional_ideal_statement='fixed distinct tweaks, conditioned B/preperm, disjoint ideal derived responses yield independent22-word tuples; c affine in SK3 and fixed SK1',new_chosen_tweak_candidates=0));print('16 direct expansions and keyed inverse diagnostics passed')
