"""Bounded candidates from exact G mask subspace and registered E/LAT models."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import json
from pathlib import Path
from research.common.structure_runtime import ref, sample3, word, write_json

def g_masks(n):
    mu=n*0x11111111;alpha=ref.rol(mu,15,32)<<32
    return mu,alpha

def mask(l=0,r=0):return (l.to_bytes(8,'little')+r.to_bytes(8,'little')).hex()
def candidates():
    rows=[]
    def add(kind,direction,start,q,im,om,provenance,priority=0):
        i=len(rows);rows.append(dict(id=f'C{i:02}',kind=kind,direction=direction,start=start,q=q,input_difference_or_mask=im,output_mask=om,schedule_model='actual SHAKE fixed key/tweak',oracle_model='external prefix CPA' if start==0 and direction=='forward' else 'internal interval diagnostic; inverse queries required' if direction=='reverse' else 'internal interval diagnostic',provenance=provenance,structural_priority=priority,predicted_sign=None))
    for ib,k in ((26,17),(27,28)):
        for q in (6,7):
            for nibmask in (1,2,4,8,3,5,15):
                mu,alpha=g_masks(nibmask);om=mask(alpha,mu) if q==6 else mask(mu,alpha)
                add('differential','forward',0,q,mask(1<<ib),om,'exact G pullback for q6; q7 additionally contains the E-round mask term and tests its attenuation',0)
            add('differential','forward',0,q,mask(1<<ib),mask(0,1<<k) if q==6 else mask(1<<k),'known A/B L5 bit followed by G; tests survival without key knowledge',1)
    for direction,start in (('forward',2),('reverse',1)):
        for ib in (26,27):
            for nibmask in (1,2):
                mu,alpha=g_masks(nibmask);add('differential',direction,start,6,mask(1<<ib),mask(alpha,mu) if direction=='forward' else mask(mu,alpha),'exact G-component cancellation at final evaluated G; internal segment, no full-cipher oracle',2)
    # Fixed linear endpoints from E-LAT/G-bijective support witnesses (not exact G trails).
    data=json.loads(_relocate(Path(__file__).resolve().parents[1] / 'results/phase3/bounds.json').read_text())['experiments']['bounds']['linear']
    for start in (0,1):
        row=next(r for r in data if r['start']==start and r['rounds']==6);masks=row['relaxed_masks'];first=mask(*[int(x,16) for x in masks[0]]);last=mask(*[int(x,16) for x in masks[-1]])
        add('linear','forward',start,6,first,last,'E signed-LAT support and G bijective relaxation witness; two-sided with original key signs',3)
        add('linear','reverse',start,6,last,first,'inverse of same registered mask path; internal inverse queries',3)
    for ib in (26,27):
        for nm in (1,2):
            mu,alpha=g_masks(nm);add('differential','forward',0,8,mask(1<<ib),mask(alpha,mu),'exact last-G mask pullback from q7, two extra E/G functions beyond known q5',2)
    assert len(rows)==48 and all(r['q']>=6 for r in rows)
    return rows

def verify_identity():
    for j in range(256):
        x=word(sample3('G-linear/check',j,0,0,8))
        for n in range(1,16):
            mu,alpha=g_masks(n);assert (ref.odd(x)&mu).bit_count()%2==(x&alpha).bit_count()%2
    # Check exact bit-vector expression for constants independently of reference evaluation.
    import z3
    from research.structural.bitvectors import odd
    for j in range(8):
        x=word(sample3('G-linear/check',j,0,0,8));assert z3.simplify(odd(z3.BitVecVal(x,64))).as_long()==ref.odd(x)
    return 256*15
if __name__=='__main__':
    count=verify_identity();rows=candidates();write_json(_REPO_ROOT / 'research/experiments/registrations/structure/longer-candidates.json', dict(version=2, registration_correction='q7 exchanged mask sees an additional E term; corrected before any discovery', candidates=rows, exact_G_linear_component_checks=count, entry='all4 discovery keys have abs(z)>=2; no predicted signs; select <=8 by registered priority/min-z/mean effect/id; validation uses same rule over8 keys; <=3 then holdout', family_policy='m=actual number of tested candidate-key cells per phase; only direct-single-bit q6-R/q7-L copies are equivalent; not independent evidence'));print(len(rows),'candidates; G linear checks',count)
