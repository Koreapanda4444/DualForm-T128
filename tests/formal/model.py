"""Functional byte/Feistel models only; no attack, probability or key-search model."""
import z3

def load_le(bs):
    assert len(bs) in (4,8) and all(b.size()==8 for b in bs)
    return z3.Concat(*reversed(bs))
def load_c(bs):
    width=8*len(bs);out=z3.BitVecVal(0,width)
    for i,b in enumerate(bs):out=out | (z3.ZeroExt(width-8,b)<<(8*i))
    return out

def store_le(x):return [z3.Extract(8*i+7,8*i,x) for i in range(x.size()//8)]
def rol_c(x,n):
    width=x.size();m=n & z3.BitVecVal(width-1,width)
    return (x<<m)|z3.LShR(x,(z3.BitVecVal(width,width)-m)&z3.BitVecVal(width-1,width))
def forward(state,key,f):
    l,r=state;return r,l^f(r^key)
def backward(state,key,f):
    l,r=state;return r^f(l^key),l

def encrypt(state,keys,functions):
    for key,f in zip(keys,functions):state=forward(state,key,f)
    return state

def decrypt(state,keys,functions):
    for key,f in zip(reversed(keys),reversed(functions)):state=backward(state,key,f)
    return state

def overlaps_code(x,y,n):
    width=x.size();limit=z3.BitVecVal((1<<width)-1,width)
    return z3.Or(z3.UGT(x,limit-n),z3.UGT(y,limit-n),z3.And(z3.ULT(x,y+n),z3.ULT(y,x+n)))
def overlaps_distance(x,y,n):return z3.If(z3.ULE(x,y),z3.ULT(y-x,n),z3.ULT(x-y,n))
