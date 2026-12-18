"""Frozen real-schedule holdout and separate fixed-c diagnostics."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import math
from research.structural.identities import worker

def statistics(r,family):
    n=r['executed'];k=r['hits'];eps=math.sqrt(math.log(2*family/.05)/(2*n));p=k/n
    r.update(rate=p,effect=p-.5,signed_correlation=2*p-1,family=family,simultaneous_hoeffding_interval=[max(0,p-eps),min(1,p+eps)],log10_bonferroni_upper=min(0,math.log10(2*family)-2*n*(p-.5)**2/math.log(10)))
    assert sum(sum(x) for x in r['strata'])==n
    assert sum(x[1] for x in r['strata'])==k
    joint=r['joint_nocarry_carry'];assert joint[1]+joint[2]==k
    r['stratum_observed_masses']=[sum(x)/n for x in r['strata']]
    r['stratum_correlation_contributions']=[(x[1]-x[0])/n for x in r['strata']]
    assert abs(sum(r['stratum_correlation_contributions'])-r['signed_correlation'])<1e-12
    r['remaining_unreported_mass']=0
    r['conditional_grade']='observed; no exact conditional masses or post-selection tests'
    r['carry_dependence_covariance']=joint[3]/n-((joint[2]+joint[3])/n)*((joint[1]+joint[3])/n)
    return r

def run(s,a):
    smoke=s.profile=='smoke';keys=2 if smoke else 16;nh=256 if smoke else 262144;nf=128 if smoke else 65536
    ph=[dict(j=j,v=v,n=nh,rounds=5,partition='holdout') for j in range(keys) for v in range(2)]
    pf=[dict(j=j,v=v,n=nf,rounds=5,partition='free-fixed-c') for j in range(keys) for v in range(2)]
    rows=s.parallel('five-round-holdout',ph,lambda p:statistics(worker(a,'holdout','five/holdout',p['j'],p['v'],p['n']),2*keys))
    free=s.parallel('five-round-free',pf,lambda p:worker(a,'free','five/free',p['j'],p['v'],p['n']))
    for r in free:
        assert sum(sum(x) for x in r['strata'])==r['executed'];assert r['joint_nocarry_carry'][1]+r['joint_nocarry_carry'][2]==r['hits']
    return dict(execution_status='completed',scientific_outcome='fresh fixed-key five-round effects; joint carry decomposition retained',grade='verified_candidate',executed=sum(r['executed'] for r in rows),oracle_queries=2*sum(r['executed'] for r in rows),normalized_only_pairs=sum(r['executed'] for r in free),holdout=rows,free_fixed_c=free,free_model='16 distinct fixed c values, not uniform average over all c or actual schedule distribution',strata_definition='bits0/1: carry-out bit input_bit in G(x),G(x^d); bits2/3: carry-in difference at output_bit and output_bit-28 in G(z),G(z^Dw)',statistics_assumption='fixed deterministic function, independent uniform-with-replacement plaintext Bernoulli model approximated by domain-separated SHAKE fixtures; ideal permutation bit null 2^127/(2^128-1); no unconditional iid assertion across a shared random permutation',limitation='full exact probabilities unresolved; conditional observed contributions are not a causal independence proof')
HANDLERS={'samples':run}
