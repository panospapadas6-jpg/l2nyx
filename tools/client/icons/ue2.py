import struct
def key121(fn): return sum(ord(c) for c in fn.lower()) & 0xff
def decrypt(path, fn):
    raw=open(path,'rb').read()
    assert raw[:28].decode('utf-16-le')=='Lineage2Ver121', raw[:28]
    k=key121(fn)
    body=bytes(b^k for b in raw[28:])
    return body
class R:
    def __init__(s,d,p=0): s.d=d; s.p=p
    def u8(s): v=s.d[s.p]; s.p+=1; return v
    def i32(s): v=struct.unpack_from('<i',s.d,s.p)[0]; s.p+=4; return v
    def u32(s): v=struct.unpack_from('<I',s.d,s.p)[0]; s.p+=4; return v
    def u16(s): v=struct.unpack_from('<H',s.d,s.p)[0]; s.p+=2; return v
    def idx(s):
        b=s.u8(); neg=b&0x80; v=b&0x3f
        if b&0x40:
            sh=6
            while True:
                b=s.u8(); v|=(b&0x7f)<<sh; sh+=7
                if not b&0x80: break
        return -v if neg else v
    def bytes(s,n): v=s.d[s.p:s.p+n]; s.p+=n; return v
def parse(d):
    r=R(d)
    h={}
    h['tag'],h['ver'],h['lic']=r.u32(),r.u16(),r.u16()
    h['flags']=r.u32()
    h['ncount'],h['noff'],h['ecount'],h['eoff'],h['icount'],h['ioff']=[r.u32() for _ in range(6)]
    h['rest']=d[r.p:r.p+64]
    r.p=h['noff']; names=[]
    for _ in range(h['ncount']):
        n=r.idx()
        s=(r.bytes(-2*n)[:-2].decode('utf-16-le') if n<0 else r.bytes(n)[:-1].decode('latin1')); fl=r.u32(); names.append((s,fl))
    r.p=h['ioff']; imps=[]
    for _ in range(h['icount']):
        imps.append(dict(cpkg=r.idx(),cname=r.idx(),pkg=r.i32(),name=r.idx()))
    r.p=h['eoff']; exps=[]
    for _ in range(h['ecount']):
        e=dict(cls=r.idx(),sup=r.idx(),pkg=r.i32(),name=r.idx(),flags=r.u32(),size=r.idx())
        e['off']=r.idx() if e['size']>0 else 0
        exps.append(e)
    return h,names,imps,exps
