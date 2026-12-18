"""Exhaustive local query signatures; no claim of global two-query impossibility."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import itertools
from research.common.structure_runtime import ref
Q=(0,1,6)

def signature(h,queries):
    anchor=ref.S[h]
    return tuple(ref.S[h^j]^anchor for j in queries if j)
def enumerate_signatures():
    pairs=[];triples=[]
    for j in range(1,16):
        groups={}
        for h in range(16):groups.setdefault(signature(h,(0,j)),[]).append(h)
        pairs.append(dict(Q=[0,j],unique=len(groups)==16,collisions=[v for v in groups.values() if len(v)>1]))
    for a,b in itertools.combinations(range(1,16),2):
        queries=(0,a,b);groups={}
        for h in range(16):groups.setdefault(signature(h,queries),[]).append(h)
        # Independent check includes all256 (h,c) values and actual outputs.
        outputs={tuple(ref.S[j^h]^c for j in queries) for h in range(16) for c in range(16)}
        unique=len(outputs)==256;assert unique==(len(groups)==16)
        triples.append(dict(Q=list(queries),unique=unique,distinct_h_c_outputs=len(outputs)))
    assert not any(r['unique'] for r in pairs) and sum(r['unique'] for r in triples)==87
    table={signature(h,Q):h for h in range(16)};assert len(table)==16
    return dict(executed=15+105,grade='exact',two_query_sets=pairs,three_query_sets=triples,unique_three_query_sets=87,frozen_Q=list(Q),lookup=[dict(signature=list(sig),h=h) for sig,h in sorted(table.items())],preprocessing_sbox_lookups=48,limitation='minimal only among z-only signatures including0; no proof against all global P/C two-query attacks')
if __name__=='__main__':
    from research.common.structure_runtime import save_result
    save_result('signatures',enumerate_signatures());print('15 pair sets ambiguous;87/105 triple sets unique, including Q=(0,1,6)')
