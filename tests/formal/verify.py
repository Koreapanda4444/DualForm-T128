"""Prove functional identities by UNSAT of explicit counterexamples."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import z3
from model import load_le,load_c,store_le,rol_c,forward,backward,encrypt,decrypt,overlaps_code,overlaps_distance

def obligations():
    rows=[]
    for width in (32,64):
        x=z3.BitVec('word'+str(width),width);bs=[z3.BitVec(f'byte{width}_{i}',8) for i in range(width//8)]
        rows.extend([(f'load_store_{width}',load_le(store_le(x))!=x),(f'store_load_{width}',z3.Or(*[a!=b for a,b in zip(store_le(load_le(bs)),bs)])),(f'C_byte_shift_matches_LE_{width}',load_c(bs)!=load_le(bs))])
        n=z3.BitVec('n'+str(width),width);m=n&z3.BitVecVal(width-1,width)
        rows.append((f'rotation_formula_{width}',rol_c(x,n)!=z3.RotateLeft(x,m)))
        y=z3.BitVec('addr_y'+str(width),width);limit=z3.BitVecVal((1<<width)-1,width);size=z3.BitVecVal(16,width)
        rows.append((f'nonwrapping_overlap_{width}',z3.And(z3.ULE(x,limit-size),z3.ULE(y,limit-size),overlaps_code(x,y,size)!=overlaps_distance(x,y,size))))
    l,r=z3.BitVecs('L R',64);k=z3.BitVec('key',64);f=z3.Function('round_function',z3.BitVecSort(64),z3.BitVecSort(64));s=(l,r)
    for name,value in [('step_decrypt_encrypt',backward(forward(s,k,f),k,f)),('step_encrypt_decrypt',forward(backward(s,k,f),k,f))]:rows.append((name,z3.Or(*[a!=b for a,b in zip(s,value)])))
    keys=[z3.BitVec(f'k{i}',64) for i in range(24)];functions=[z3.Function(f'F{i}',z3.BitVecSort(64),z3.BitVecSort(64)) for i in range(24)]
    for name,value in [('24_round_decrypt_encrypt',decrypt(encrypt(s,keys,functions),keys,functions)),('24_round_encrypt_decrypt',encrypt(decrypt(s,keys,functions),keys,functions))]:rows.append((name,z3.Or(*[a!=b for a,b in zip(s,value)])))
    from model import c_substitute,spec_substitute,even_model,odd_model,odd_wide_spec
    x=z3.BitVec('function_input',64)
    rows.extend([('Boolean_substitution_matches_table',c_substitute(x)!=spec_substitute(x)),('even_function_matches_spec',even_model(x)!=even_model(x,spec_substitute)),('odd_32bit_matches_wide_spec',odd_model(x)!=odd_wide_spec(x))])
    return rows

def verify(output=None):
    results=[]
    for name,counterexample in obligations():
        solver=z3.Solver();solver.set(timeout=120000,max_memory=512);solver.add(counterexample);query=solver.sexpr();start=time.monotonic();result=solver.check();elapsed=time.monotonic()-start
        row=dict(name=name,result=str(result),seconds=elapsed,query_sha256=hashlib.sha256(query.encode()).hexdigest());results.append(row)
        if result!=z3.unsat:raise AssertionError((name,str(result),solver.reason_unknown() if result==z3.unknown else str(solver.model())))
        if output:(output/'queries').mkdir(parents=True,exist_ok=True);(output/'queries'/(name+'.smt2')).write_text(query+'\n(check-sat)\n')
    report=dict(status='PASS',solver=z3.get_version_string(),obligations=results,proof_level='functional SMT model; trusted Z3 UNSAT decisions, no independent certificate checker',assumptions=['arbitrary deterministic64-bit round functions','same fixed24 subkeys in both directions','nonwrapping valid flat-address buffers for overlap lemma'],not_proved=['C source equivalence for all inputs','OpenSSL implementation','memory ownership or arbitrary caller pointers','cryptographic attack resistance'])
    if output:(output/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();r=verify(a.output);print(len(r['obligations']),'functional obligations: UNSAT counterexamples; PASS')
