
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import json
import subprocess
import sys

from tests import reference as ref
for j,r,n in [(0,4,256),(3,8,128),(7,24,64)]:
    k=ref.sample('bias-key',j,0,0,32);t=ref.sample('bias-tweak',j,0,0,16);sk=ref.schedule(k,t)
    count=0
    for i in range(n):
        p=ref.sample('bias-plain',j,r,i,16);p2=bytearray(p);p2[3]^=128
        c=ref.encrypt(sk,p,r);c2=ref.encrypt(sk,p2,r);count+=((c[0]^c2[0])>>1)&1
    row=json.loads(subprocess.check_output([sys.argv[1],'bias',str(_command_arg(j)),str(_command_arg(r)),str(_command_arg(n)),'0','60','v1'],text=True))
    assert row['counts']==[count] and row['executed']==n
print('C worker sample/bit counts match independent Python oracle')
for j,r,v,n in [(0,2,0,16),(3,8,2,16),(7,24,3,16)]:
    k=ref.sample('related-key',j,0,0,32);counts=[0]*128
    a,b=[(1,0),(0,1),(1,1),(1<<63,1<<63)][v]
    for i in range(n):
        t=ref.sample('related-tweak',4*j+v,r,i,16);p=ref.sample('related-plain',4*j+v,r,i,16)
        import struct
        tl,tr=struct.unpack('<QQ',t);pl,pr=struct.unpack('<QQ',p)
        t2=struct.pack('<QQ',tl^a,tr^b);p2=struct.pack('<QQ',pl^b,pr^a)
        c=ref.encrypt(ref.schedule(k,t),p,r);d=ref.encrypt(ref.schedule(k,t2),p2,r)
        for bit in range(128):counts[bit]+=((c[bit//8]^d[bit//8])>>(bit%8))&1
    row=json.loads(subprocess.check_output([sys.argv[1],'related',str(_command_arg(j)),str(_command_arg(r)),str(_command_arg(n)),str(_command_arg(v)),'60','v1'],text=True))
    assert row['counts']==counts and row['executed']==n
print('Related-tweak generation and all 128 bit counts match Python')
