
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import ast
from pathlib import Path
import inspect
import sys

from research.key_schedule.transcript_recovery import recover3, chosen_plaintexts, NoCandidate
from research.common.exact_runtime import ref, sample2
assert list(inspect.signature(recover3).parameters)==['transcript']
source=inspect.getsource(recover3)
assert all(word not in source for word in ('schedule(', 'c_oracle(', "['sk']", "['trace']"))
k=sample2('recovery-test/key',0,0,0,32);t=sample2('recovery-test/tweak',0,0,0,16);sk=ref.schedule(k,t)
transcript=[(p,ref.encrypt(sk,p,3)) for p in chosen_plaintexts()]
found,cost=recover3(transcript);assert found==sk[:3] and cost['sbox_comparisons']<=4096
bad=list(transcript);p,c=bad[7];bad[7]=(p,bytes([c[0]^1])+c[1:])
try:recover3(bad)
except NoCandidate:pass
else:raise AssertionError('tampered transcript accepted')
print('Transcript-only interface, key-free query plan and tamper rejection passed')
