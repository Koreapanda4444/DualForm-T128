
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
from functools import reduce
import operator
from research.common.exact_runtime import sample2, c_oracle, ref
ROUNDS=[3,4,5,6,8,12,24]
POSITIONS=[0,7,8,15,16,23,24,31]

def run(s,a):
    keys=1 if s.profile=='smoke' else 8;bases=1 if s.profile=='smoke' else 8;positions=POSITIONS[:2] if s.profile=='smoke' else POSITIONS
    params=[dict(partition='integral-screening',j=j,position=pos,n=bases,rounds=ROUNDS) for j in range(keys) for pos in positions]
    def execute(p):
        j,pos=p['j'],p['position'];k=sample2('integral/discovery/key',j,0,0,32);t=sample2('integral/discovery/tweak',j,0,0,16)
        plains=[];normalized=[]
        for base_index in range(bases):
            raw=sample2('integral/discovery/base',j,0,pos*8+base_index,16)
            value=int.from_bytes(raw,'little')&~(15<<(4*pos));normalized.append(value)
            plains.extend((value|(v<<(4*pos))).to_bytes(16,'little') for v in range(16))
        rows=c_oracle(a.build_dir,[(k,t,x) for x in plains],a.config);sk=ref.schedule(k,t)
        balances=[[0]*128 for q in ROUNDS];cubes=[];whole=[0]*len(ROUNDS)
        for bi in range(bases):
            group=rows[16*bi:16*(bi+1)];xor=[]
            # Independent Python replays every member of every cube, not just a stored checksum.
            independent=[ref.encrypt(sk,x,trace=True) for x in plains[16*bi:16*(bi+1)]]
            for qi,q in enumerate(ROUNDS):
                assert all(v['trace'][q]==w[q] for v,w in zip(group,independent))
                total=reduce(operator.xor,(int.from_bytes(bytes.fromhex(r['trace'][q]),'little') for r in group),0)
                xor.append(total.to_bytes(16,'little').hex());whole[qi]+=total==0
                for b in range(128):balances[qi][b]+=((total>>b)&1)==0
            cubes.append(dict(base_index=bi,normalized_base=normalized[bi].to_bytes(16,'little').hex(),xor_by_round=xor))
        return dict(executed=bases,cubes=cubes,balance_counts=balances,whole128_zero_counts=whole,
            duplicate_normalized_bases=bases-len(set(normalized)),oracle_queries=bases*16,verification_queries=bases*16,
            j=j,position=pos,n=bases,independent_replay_status='all cube members and requested prefixes matched Python')
    rows=s.parallel('integral',params,execute)
    return dict(executed=keys*len(positions)*bases,cubes=keys*len(positions)*bases,generated_plaintexts=keys*len(positions)*bases*16,
        plaintext_prefix_evaluations=keys*len(positions)*bases*16*len(ROUNDS),cube_round_observations=keys*len(positions)*bases*len(ROUNDS),
        statistical_cells=keys*len(positions)*len(ROUNDS)*128,cubes_per_cell=bases,round_counts=ROUNDS,rows=rows,
        additional_hypotheses_in_this_initial_screen=0,scientific_outcome='fixed integral screening; observed cube balances are not a universal integral proof',
        limitation='only8 cubes per statistical cell in standard; even all8 balanced bits do not pass the57344-cell conservative family threshold')
HANDLERS={'integral':run}

# A single concrete hypothesis registered after discovery and before these independent inputs.
def extra_integral(s,a):
    import json
    from pathlib import Path
    from research.common.exact_runtime import sha
    definition=json.loads(_relocate(_REPO_ROOT / 'research/experiments/registrations/transcript/extra_hypotheses.json').read_text())
    if s.profile=='standard':
        import gzip
        initial=json.loads(gzip.decompress(_relocate(__import__('support').ROOT / 'research/results/phase2/integral.json.gz').read_bytes()))['data']
        assert sha(initial['rows'])==definition['source_data_hash'],'integral hypothesis source changed'
    h=definition['hypotheses'][0];keys=1 if s.profile=='smoke' else h['new_keys'];bases=2 if s.profile=='smoke' else h['new_bases_per_key']
    def execute(p):
        j=p['j'];label=h['partition'];pos=h['active_nibble'];q=h['q']
        k=sample2(label+'/key',j,0,0,32);t=sample2(label+'/tweak',j,0,0,16);sk=ref.schedule(k,t)
        plains=[]
        for bi in range(bases):
            v=int.from_bytes(sample2(label+'/base',j,0,bi,16),'little')&~(15<<(4*pos))
            plains.extend((v|(x<<(4*pos))).to_bytes(16,'little') for x in range(16))
        rows=c_oracle(a.build_dir,[(k,t,x) for x in plains],a.config);values=[]
        for bi in range(bases):
            group=rows[16*bi:16*(bi+1)];ps=plains[16*bi:16*(bi+1)]
            assert all(ref.encrypt(sk,p,q).hex()==r['trace'][q] for p,r in zip(ps,group))
            values.append(reduce(operator.xor,(int.from_bytes(bytes.fromhex(r['trace'][q]),'little') for r in group),0))
        return dict(executed=bases,j=j,n=bases,k=sum(v==0 for v in values),raw_whole_xor=[v.to_bytes(16,'little').hex() for v in values],
            oracle_queries=bases*16,verification_queries=bases*16,independent_replay_status='every C cube member matched Python')
    rows=s.parallel('integral-extra',[dict(partition=h['partition'],j=j,n=bases,hypothesis_hash=sha(definition)) for j in range(keys)],execute)
    return dict(executed=keys*bases,hypothesis=h,rows=rows,whole_zero_count=sum(r['k'] for r in rows),
        scientific_outcome='independent confirmation of a base-dependent 3-round cube phenomenon; no universal-for-all-bases proof')

HANDLERS['integral-extra']=extra_integral
