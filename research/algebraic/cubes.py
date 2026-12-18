"""All cube members independently replayed; exact conditions separated from observed counts."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import hashlib
import json
import subprocess
import struct
from research.common.structure_runtime import ref, sample3, executable, word
MASK=(1<<32)-1

def carry2(x):
    a,b=x&MASK,x>>32;a=(a+ref.rol(b,7,32))&MASK;b^=ref.rol(a,11,32);a^=ref.rol(b,17,32);v=ref.rol(a,5,32);total=(b+v)&MASK
    return (b&v)|((b|v)&(~total&MASK))

def one(a,j,n):
    row=json.loads(subprocess.check_output([executable(a.build_dir,'cube_worker',a.config),str(_command_arg(j)),str(_command_arg(n))],text=True));assert row['executed']==n and row['mismatches']==0
    key=sample3('cube/key',j,0,0,32);tweak=sample3('cube/tweak',j,0,0,16);keys=ref.schedule(key,tweak);digest=hashlib.sha256();counts=dict(V_zero=0,substitution_zero=0,q3_whole_zero=0,q4_whole_zero=0,q3_and_q4_whole_zero=0);bases=[]
    for bi,cube in enumerate(row['cubes']):
        raw=bytearray(sample3('cube/base',j,0,bi,16));raw[3]&=15;assert raw.hex()==cube['base'];bases.append(bytes(raw));uu=vv=ww=ss=cx=zz=0
        for v in range(16):
            p=raw.copy();p[3]|=v<<4;l,r=struct.unpack('<QQ',p);u=l^ref.even(r^keys[0]);val=r^ref.odd(u^keys[1]);w=u^ref.even(val^keys[2]);z=val^ref.odd(w^keys[3]);uu^=u;vv^=val;ww^=w;zz^=z;ss^=sum(ref.S[((val^keys[2])>>(4*i))&15]<<(4*i) for i in range(16));cx^=carry2(u^keys[1]);digest.update(struct.pack('<QQQQ',val,w,w,z))
        assert cube['xor_u']==f'{uu:016x}' and cube['xor_v']==f'{vv:016x}' and cube['xor_w']==f'{ww:016x}' and cube['substitution_xor']==f'{ss:016x}' and cube['carry2_xor']==f'{cx:08x}'
        assert cube['xor_q4_R']==f'{zz:016x}'
        assert uu==0 and (vv&MASK)==0 and vv>>32==((cx<<1)&MASK)
        assert (vv==0 and ww==0)==(vv==0 and ss==0)
        q3=vv==ww==0;q4=ww==int(cube['xor_q4_R'],16)==0;counts['V_zero']+=vv==0;counts['substitution_zero']+=ss==0;counts['q3_whole_zero']+=q3;counts['q4_whole_zero']+=q4;counts['q3_and_q4_whole_zero']+=q3 and q4
    assert digest.hexdigest()==row['member_q3_q4_sha256'];assert len(set(bases))==n
    row.update(counts=counts,key_index=j,independent_replay='every q3/q4 member included in matching SHA256 ordered stream; all state XOR/carry conditions directly compared',duplicate_bases=0);return row

def run(s,a):
    keys,n=(1,2) if s.profile=='smoke' else (16,128);rows=s.parallel('cubes',[dict(j=j,n=n,partition='new-cube-fixtures',rounds=[3,4]) for j in range(keys)],lambda p:one(a,p['j'],p['n']))
    return dict(execution_status='completed',scientific_outcome='base-dependent cube phenomenon decomposed into exact V/S-XOR conditions',grade='observed',executed=keys*n,generated_plaintexts=keys*n*16,plaintext_prefix_observations=keys*n*16*2,rows=rows,counts={k:sum(r['counts'][k] for r in rows) for k in rows[0]['counts']},exact_properties=['xor_u=0','xor_v lower32=0','xor_v upper32=(xor second-add carry-out)<<1','whole q3 zero iff V=0 and per-nibble S-XOR=0'],controls=0,other_attack_hypotheses=0,limitation='whole128 XOR0 is not universal; exact internal necessary/sufficient condition is not an external key-recovery attack')
HANDLERS={'cubes':run}
