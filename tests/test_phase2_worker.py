import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research/phase2'))
from observations import worker,ROUNDS
from support import sample2,ref
p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True);p.add_argument('--config',default='Release');a=p.parse_args()
row=worker(a,'roundwise','roundwise/observation',0,0,64,0,ROUNDS,31,1)
k=sample2('roundwise/observation/key',0,0,0,32);t=sample2('roundwise/observation/tweak',0,0,0,16);sk=ref.schedule(k,t)
counts=[0]*len(ROUNDS)
for i in range(64):
 plain=sample2('roundwise/observation/plain',0,0,i,16);p2=bytearray(plain);p2[3]^=128
 first=ref.encrypt(sk,plain,trace=True);second=ref.encrypt(sk,p2,trace=True)
 for ri,q in enumerate(ROUNDS):counts[ri]+=((bytes.fromhex(first[q])[0]^bytes.fromhex(second[q])[0])>>1)&1
assert counts==row['raw_counts'] and row['identity_mismatches']==0
assert row['first_plain']==sample2('roundwise/observation/plain',0,0,0,16).hex()
assert row['first_tweak']==t.hex()
print('Phase2 C input generator, full prefix trace and selected bit counts match independent Python')
