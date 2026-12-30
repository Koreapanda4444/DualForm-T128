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

SBOX=(12,5,6,11,9,0,10,13,3,14,15,8,4,7,1,2)
def spec_substitute(x):
    out=z3.BitVecVal(0,64)
    for i in range(16):
        nib=z3.Extract(4*i+3,4*i,x);value=z3.BitVecVal(SBOX[-1],4)
        for k in range(14,-1,-1):value=z3.If(nib==k,z3.BitVecVal(SBOX[k],4),value)
        out=out | (z3.ZeroExt(60,value)<<(4*i))
    return out

def c_substitute(x):
    mask=z3.BitVecVal(0x1111111111111111,64);a=x&mask;b=z3.LShR(x,1)&mask;c=z3.LShR(x,2)&mask;d=z3.LShR(x,3)&mask
    y0=a^c^(b&c)^d
    y1=b^(a&b&c)^d^(b&d)^(a&b&d)^(c&d)^(a&c&d)
    y2=mask^(a&b)^c^d^(a&d)^(b&d)^(a&b&d)^(a&c&d)
    y3=mask^a^b^(b&c)^(a&b&c)^d^(a&b&d)^(a&c&d)
    return y0|(y1<<1)|(y2<<2)|(y3<<3)

def even_model(x,substitute=c_substitute):
    y=substitute(x);return y^z3.RotateLeft(y,11)^z3.RotateLeft(y,37)

def odd_model(x):
    a,b=z3.Extract(31,0,x),z3.Extract(63,32,x);a=a+z3.RotateLeft(b,7);b=b^z3.RotateLeft(a,11);a=a^z3.RotateLeft(b,17);b=b+z3.RotateLeft(a,5);return z3.Concat(b,a)

def odd_wide_spec(x):
    mask=z3.BitVecVal(0xffffffff,64)
    def rot(v,n):return ((v<<n)|z3.LShR(v,32-n))&mask
    a=x&mask;b=z3.LShR(x,32);a=(a+rot(b,7))&mask;b=b^rot(a,11);a=a^rot(b,17);b=(b+rot(a,5))&mask
    return a|(b<<32)
