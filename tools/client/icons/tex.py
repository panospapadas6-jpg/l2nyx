import struct, json
from ue2 import *
def props(d, p, names):
    r=R(d,p); out={}
    while True:
        ni=r.idx(); nm=names[ni][0]
        if nm=='None': break
        info=r.u8(); t=info&0xf; sc=(info>>4)&7; arr=info&0x80
        if t==10:  # struct
            sname=names[r.idx()][0]
        size={0:1,1:2,2:4,3:12,4:16}.get(sc)
        if sc==5: size=r.u8()
        elif sc==6: size=r.u16() if hasattr(r,'u16') else struct.unpack_from('<H',d,r.p)[0]; 
        elif sc==7: size=r.i32()
        if sc==6 and not hasattr(r,'u16'): r.p+=2
        if arr and t!=3:
            b=r.u8()
            if b&0x80: r.p+=1
        if t==3: out[nm]=bool(arr); continue
        val=d[r.p:r.p+size]; r.p+=size
        out[nm]=val
    return out, r.p
