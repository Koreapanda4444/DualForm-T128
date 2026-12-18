
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

from research.common.exact_runtime import ref, sample2, inverse_linear

def linear(x):return x^ref.rol(x,11)^ref.rol(x,37)

def analyze():
    S=ref.S;ddt=[[0]*16 for _ in range(16)];alt=[[0]*16 for _ in range(16)]
    for a in range(16):
        for x in range(16):ddt[a][S[x]^S[x^a]]+=1
    for x in range(16):
        for y in range(16):alt[x^y][S[x]^S[y]]+=1
    assert ddt==alt
    walsh=[[sum((-1)**(((a&x).bit_count()^(b&S[x]).bit_count())&1) for x in range(16)) for b in range(16)] for a in range(16)]
    for b in range(16):
        v=[1 if (b&S[x]).bit_count()%2==0 else -1 for x in range(16)]
        for stride in (1,2,4,8):
            for base in range(0,16,2*stride):
                for j in range(stride):
                    u,w=v[base+j],v[base+j+stride];v[base+j],v[base+j+stride]=u+w,u-w
        assert v==[walsh[a][b] for a in range(16)]
    anf=[]
    for b in range(4):
        coeff=[(S[x]>>b)&1 for x in range(16)]
        for i in range(4):
            for x in range(16):
                if x&(1<<i):coeff[x]^=coeff[x^(1<<i)]
        terms=[m for m,c in enumerate(coeff) if c]
        for x in range(16):assert sum(1 for m in terms if m&x==m)%2==((S[x]>>b)&1)
        anf.append(dict(monomial_masks=terms,degree=max(m.bit_count() for m in terms)))
    structures=[(d,ds[0]) for d in range(1,16) if len(ds:=sorted({S[x]^S[x^d] for x in range(16)}))==1]
    cols=[linear(1<<i) for i in range(64)]
    rows=[sum(((cols[c]>>r)&1)<<c for c in range(64))|(1<<(64+r)) for r in range(64)]
    for c in range(64):
        pivot=next(r for r in range(c,64) if (rows[r]>>c)&1);rows[c],rows[pivot]=rows[pivot],rows[c]
        for r in range(64):
            if r!=c and (rows[r]>>c)&1:rows[r]^=rows[c]
    inverse_rows=[r>>64 for r in rows]
    for i in range(64):
        y=linear(1<<i);got=sum(((row&y).bit_count()%2)<<b for b,row in enumerate(inverse_rows))
        assert got==1<<i and inverse_linear(y)==got
    for i in range(256):
        x=int.from_bytes(sample2('components/check',i,0,0,8),'little')
        assert inverse_linear(linear(x))==x and (linear(x).bit_count()^x.bit_count())%2==0
    one_nibble=[]
    for pos in range(16):
        one_nibble.append(min(1+sum(bool((linear(v<<(4*pos))>>(4*j))&15) for j in range(16)) for v in range(1,16)))
    assert not structures and max(max(r) for r in ddt[1:])==4
    assert max(abs(walsh[a][b]) for a in range(1,16) for b in range(1,16))==8
    return dict(executed=256,ddt=ddt,signed_walsh=walsh,coordinate_anf=anf,inverse_sbox=[S.index(i) for i in range(16)],
        nonzero_full_output_xor_structures=structures,ddt_max_nonzero=4,walsh_max_nonzero=8,
        linear_rank=64,inverse_matrix_rows=[f'{x:016x}' for x in inverse_rows],bit_column_weights=[x.bit_count() for x in cols],
        bit_branch_number=4,bit_branch_proof='parity is preserved, total weight even; weight2 would require a unit column of weight1, but all columns have weight3; unit input achieves4',
        one_nibble_inputs_minimum_found=one_nibble,nibble_optimality_proved=False,
        independent_checks=['ordered-pair DDT','Hadamard Walsh','ANF truth-table reconstruction','Gaussian inverse vs closed form'],outcome='exact component properties only')

def run(s,a):return s.task('components',dict(partition='exact',n=256),analyze)
HANDLERS={'components':run}
if __name__=='__main__':
    import json
    print(json.dumps(analyze(),indent=2))
