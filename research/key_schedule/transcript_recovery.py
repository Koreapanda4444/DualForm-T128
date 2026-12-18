"""Attack functions take external plaintext/ciphertext pairs, never verifier keys."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import struct
from research.common.exact_runtime import ref, inverse_linear, inverse_even, inverse_odd

class NoCandidate(Exception):pass

def chosen_plaintexts():return [struct.pack('<QQ',0,j*0x1111111111111111) for j in range(16)]

def recover3(transcript):
    if len(transcript)!=16:raise ValueError('16 external pairs required')
    z=[]
    for p,c in transcript:
        l,r=struct.unpack('<QQ',p);a,_=struct.unpack('<QQ',c)
        z.append(inverse_linear(inverse_odd(a^r)^l))
    k0=mask=compares=0
    for nib in range(16):
        candidates=[]
        for guess in range(16):
            p0=struct.unpack('<QQ',transcript[0][0])[1]
            cm=((z[0]>>(4*nib))&15)^ref.S[((p0>>(4*nib))&15)^guess]
            good=True
            for j,(p,_) in enumerate(transcript):
                r=struct.unpack('<QQ',p)[1];compares+=1
                if ref.S[((r>>(4*nib))&15)^guess]^cm != (z[j]>>(4*nib))&15:good=False;break
            if good:candidates.append((guess,cm))
        if len(candidates)!=1:raise NoCandidate('nibble mask not uniquely transcript-consistent')
        g,cm=candidates[0];k0|=g<<(4*nib);mask|=cm<<(4*nib)
    k1=mask^ref.rol(mask,11)^ref.rol(mask,37)
    l,r=struct.unpack('<QQ',transcript[0][0]);a,b=struct.unpack('<QQ',transcript[0][1])
    u=l^ref.even(r^k0);k2=a^inverse_even(b^u)
    recovered=(k0,k1,k2)
    if any(ref.encrypt(recovered,p,3)!=c for p,c in transcript):raise NoCandidate('full replay rejected')
    return recovered,dict(sbox_comparisons=compares,mask_initialization_lookups=256,attack_queries=16,round_start=0,round_count=3)
