
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import sys,struct
from pathlib import Path

from research.common.exact_runtime import ref, sample2
from research.differential.observations import worker
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--build-dir',default='build');parser.add_argument('--config',default='Release');a=parser.parse_args();rs=[3,5,8,24];n=32;j=1
for mode,ib,ob,v in [('diff',35,71,2),('linear',0,0,0),('cdiff',35,71,2),('clin',16,108,0),('chosen',0,0,0),('chosen',0,0,1),('chosen',0,0,2),('chosen',0,0,3),('ctweak',0,71,2)]:
 label='worker-check/discovery';k=sample2(label+'/key',j,0,0,32);t=sample2(label+'/tweak',j,0,0,16);base=ref.schedule(k,t)
 cols=128 if mode in ('diff','chosen') else 1024 if mode=='linear' else 1;counts=[0]*(len(rs)*cols)
 for i in range(n):
  p=sample2(label+'/plain',j,0,(v<<32)|i,16);sk=base
  if mode in ('chosen','ctweak'):
   t=sample2(label+'/tweak',j,0,(v<<32)|i,16);l,r=struct.unpack('<QQ',t);aa,bb=[(1,0),(0,1),(1,1),(1<<63,1<<63)][v];t2=struct.pack('<QQ',l^aa,r^bb)
   l,r=struct.unpack('<QQ',p);p2=struct.pack('<QQ',l^bb,r^aa);sk=ref.schedule(k,t);sk2=ref.schedule(k,t2)
  else:
   p2=bytearray(p);p2[ib//8]^=1<<(ib%8);sk2=base
  for ri,q in enumerate(rs):
   c=ref.encrypt(sk,p,q)
   if mode in ('linear','clin'):
    if mode=='clin':counts[ri]+=((p[ib//8]>>(ib%8))&1)==((c[ob//8]>>(ob%8))&1)
    else:
     for x in range(32):
      for y in range(32):counts[ri*1024+x*32+y]+=((p[x//2]>>((4*x)%8))&1)==((c[y//2]>>((4*y)%8))&1)
   else:
    d=ref.encrypt(sk2,p2,q)
    for b in range(cols):
     bit=b if cols==128 else ob;counts[ri*cols+b]+=((c[bit//8]^d[bit//8])>>(bit%8))&1
 row=worker(a,mode,label,j,v,n,0,rs,ib,ob);assert row['raw_counts']==counts,mode
 print(mode,'independent counts matched')
