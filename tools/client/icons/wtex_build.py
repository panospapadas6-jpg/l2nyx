"""Clones retail weapon materials into our own package with recolored diffuse textures.
usage: wtex_build.py <decoded LineageWeaponsTex> <jobs.json> <out.utx>
jobs.json: {"<source material name>": ["<new prefix>", "<scheme>"]}"""
import sys,struct,json,uuid,os
import numpy as np
sys.path.insert(0,'.')
from ue2 import R, parse
import dxtnp
def cidx(v):
    neg=v<0; v=abs(v)
    b0=(0x80 if neg else 0)|(v&0x3f); v>>=6
    if v: b0|=0x40
    out=bytes([b0])
    while v:
        b=v&0x7f; v>>=7
        if v: b|=0x80
        out+=bytes([b])
    return out
SCHEMES={
 'titanium':[(0,(12,18,30)),(0.35,(60,85,120)),(0.6,(130,170,210)),(0.85,(200,230,250)),(1,(255,255,255))],
 'dreadarmor':[(0,(3,1,2)),(0.5,(22,4,7)),(0.75,(80,9,13)),(0.92,(165,25,22)),(1,(235,80,45))],
 'blacksilver':[(0,(3,3,4)),(0.45,(22,22,26)),(0.7,(85,87,96)),(0.88,(185,190,200)),(1,(245,248,255))],
 'blackgold':[(0,(4,3,2)),(0.45,(26,20,10)),(0.7,(95,70,25)),(0.88,(205,160,60)),(1,(255,235,160))],
 'black':[(0,(2,2,3)),(0.5,(14,14,17)),(0.75,(45,45,52)),(0.9,(110,24,24)),(1,(220,70,50))],
 'dread':[(0,(4,1,2)),(0.45,(30,4,8)),(0.7,(120,12,16)),(0.88,(220,50,30)),(1,(255,160,80))],
}
def recolor(img,scheme,mix=0.88,gain=1.12):
    st=SCHEMES[scheme]; L=np.clip((0.3*img[...,0]+0.59*img[...,1]+0.11*img[...,2])/255*gain,0,1)
    xs=[s[0] for s in st]; out=np.stack([np.interp(L,xs,[s[1][k] for s in st]) for k in range(3)],-1)
    res=img.copy(); res[...,:3]=out*mix+img[...,:3]*(1-mix)
    if PROTECT_SKIN:
        rgb=img[...,:3]/255; mx=rgb.max(-1); mn=rgb.min(-1); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
        r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
        hue=np.degrees(np.arctan2(np.sqrt(3)*(g-b),2*r-g-b))%360
        skin=(hue>8)&(hue<28)&(sat>0.2)&(sat<0.55)&(mx>0.4)&(r>g)&(g>b)
        res[skin]=img[skin]
    return res
PROTECT_SKIN=os.environ.get('PROTECT_SKIN')=='1'
FADE=[int(x) for x in os.environ['NYX_FADECOLOR'].split(',')] if os.environ.get('NYX_FADECOLOR') else None
cur_cls=[None]
TN={1:'byte',2:'int',3:'bool',4:'float',5:'obj',6:'name',10:'struct'}
SIZEC={1:0,2:1,4:2,12:3,16:4}
import os
SRC_PATH,SRC_PKG,JOBS,OUT=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
OUT_PKG=os.path.splitext(os.path.basename(OUT))[0]
_raw=open(SRC_PATH,'rb').read()
if _raw[:4]==bytes.fromhex('c1832a9e'): src=_raw
elif _raw[:28].decode('utf-16-le','ignore').startswith('Lineage2Ver1'):
    _h=_raw[:28].decode('utf-16-le'); _k=0xAC if _h.startswith('Lineage2Ver111') else sum(ord(c) for c in os.path.basename(SRC_PATH).lower())&0xff
    src=(np.frombuffer(_raw[28:],np.uint8)^_k).tobytes()
else: src=_raw
del _raw
h,N,I,E=parse(src); names=[n[0] for n in N]
jobs=json.load(open(JOBS))
def oname(ix): return I[-ix-1]['name'] if ix<0 else E[ix-1]['name'] if ix>0 else 0
def cls(i): c=E[i]['cls']; return names[I[-c-1]['name']] if c<0 else names[E[c-1]['name']]
# ---- output tables
onames=[]; oname_ix={}
def nm(s):
    if s not in oname_ix: oname_ix[s]=len(onames); onames.append(s)
    return oname_ix[s]
for s in ('None','Core','Engine','Package','Class',SRC_PKG): nm(s)
oimps=[]; imp_ix={}
def imp(cpkg,cname,outer,name):
    key=(cpkg,cname,outer,name)
    if key not in imp_ix: oimps.append(key); imp_ix[key]=-len(oimps)
    return imp_ix[key]
P_CORE=imp('Core','Package',0,'Core'); P_ENG=imp('Core','Package',0,'Engine'); P_WT=imp('Core','Package',0,SRC_PKG)
def class_imp(c): return imp('Core','Class',P_ENG,c)
def src_import(i):  # import chain of source export i
    e=E[i]; outer=P_WT
    chain=[]; p=e['pkg']
    while p>0: chain.append(p-1); p=E[p-1]['pkg']
    for g in reversed(chain): outer=imp('Core','Package',outer,names[E[g]['name']])
    return imp('Engine',cls(i),outer,names[e['name']])
oexps=[]  # [cls, name, body]
def src_imp(ix):
    x=I[-ix-1]
    outer=src_imp(x['pkg']) if x['pkg']<0 else 0
    return imp(names[x['cpkg']],names[x['cname']],outer,names[x['name']])
done={}
def props_rewrite(d,p,fix_obj):
    r=R(d,p); out=b''
    while True:
        ni=r.idx(); n=names[ni]
        if n=='None': out+=cidx(nm('None')); return out,r.p
        info=r.u8(); t=info&0xf; sc=(info>>4)&7; arr=info&0x80
        sname=r.idx() if t==10 else None
        sp0=r.p
        size={0:1,1:2,2:4,3:12,4:16}.get(sc)
        if sc==5: size=r.u8()
        elif sc==6: size=struct.unpack_from('<H',d,r.p)[0]; r.p+=2
        elif sc==7: size=r.i32()
        rawsz=d[sp0:r.p]
        arrb=b''
        if arr and t!=3:
            b=r.u8(); arrb=bytes([b])
            if b&0x80: arrb+=bytes([r.u8()])
        if t==3: out+=cidx(nm(n))+bytes([info])+rawsz; continue
        val=d[r.p:r.p+size]; r.p+=size
        if t==5:
            val=cidx(fix_obj(n,R(val).idx()))
        if t==6: val=cidx(nm(names[R(val).idx()]))
        if t==10 and names[sname]=='Color' and FADE and cur_cls[0] in ('FadeColor','ConstantColor'):
            val=bytes([FADE[2],FADE[1],FADE[0],FADE[3]])
        assert t not in (9,14,15,7,13), (n,t)
        L=len(val)
        if L in SIZEC: sc2=SIZEC[L]; szb=b''
        else: sc2=5; szb=bytes([L])
        out+=cidx(nm(n))+bytes([(info&0x8f)|(sc2<<4)])+(cidx(nm(names[sname])) if t==10 else b'')+szb+arrb+val
def ustr(s): b=s.encode('latin1')+b'\x00'; return cidx(len(b))+b
TEXONLY=os.environ.get('NYX_TEXONLY')=='1'
def diffuse_of(i):
    """local export behind a material's Diffuse/Material/Texture property (None if not local)"""
    e=E[i]; d=src[e['off']:e['off']+e['size']]; found={}
    def grab(pn,ix):
        if ix>0: found.setdefault(pn,ix-1)
        return 0
    props_rewrite(d,0,grab)
    for pn in ('Diffuse','Material','Texture','Material1','SelfIllumination'):
        if pn in found: return found[pn]
    return None
def clone(i,prefix,scheme,role=None):
    key=(i,prefix)
    if key in done: return done[key]
    c=cls(i); e=E[i]; d=src[e['off']:e['off']+e['size']]
    if TEXONLY and role=='root' and c!='Texture':
        ch=diffuse_of(i)
        r=clone(ch,prefix,scheme,'root') if ch is not None else 0
        done[key]=r; return r
    if c in ('Cubemap','Palette','ScriptedTexture','ShadowBitmapMaterial') or (c=='Texture' and role not in ('Diffuse','root')):
        done[key]=src_import(i); return done[key]
    newname=prefix+'_'+names[e['name']]
    slot=len(oexps); oexps.append(None); ref=slot+1; done[key]=ref
    renames={}
    def fix(pn,ix):
        if ix>0:
            ch=ix-1; r2=clone(ch,prefix,scheme, pn if pn in ('Diffuse','Opacity') else ('root' if pn=='Material' and c=='FinalBlend' else pn))
            if r2>0: renames[names[E[ch]['name']]]=prefix+'_'+names[E[ch]['name']]
            return r2
        if ix<0: return src_imp(ix)
        return 0
    cur_cls[0]=c
    body,pend=props_rewrite(d,0,fix)
    cur_cls[0]=None
    tail=d[pend:]
    if c=='Texture':
        body=(body,)+texture_tail(i,tail,pend,newname,scheme)
    else:
        for old,new in renames.items(): tail=tail.replace(ustr(old),ustr(new))
        body+=tail
    oexps[slot]=[class_imp(c),nm(newname),body,i]
    return ref
def texture_tail(i,tail,pend,newname,scheme):
    e=E[i]; base=e['off']+pend
    # find mip block
    from tex import props as P
    pr,_=P(src,e['off'],N)
    fmt=pr['Format'][0] if 'Format' in pr else 5
    us=struct.unpack('<i',pr['USize'])[0]; vs=struct.unpack('<i',pr['VSize'])[0]
    for q in range(len(tail)-6):
        cnt=tail[q]
        if not 0<cnt<14: continue
        skip=struct.unpack_from('<i',tail,q+1)[0]
        r=R(tail,q+5); sz=r.idx()
        if sz>0 and skip==base+r.p+sz: break
    else: raise ValueError('no mips '+names[e['name']])
    r=R(tail,q+1); mips=[]
    for _ in range(cnt):
        skip=r.i32(); sz=r.idx(); data=tail[r.p:r.p+sz]; r.p+=sz; w,hh=r.i32(),r.i32(); ub,vb=r.u8(),r.u8(); mips.append((w,hh,ub,vb,data))
    assert r.p==len(tail),(r.p,len(tail))
    img=dxtnp.decode(mips[0][4],fmt,mips[0][0],mips[0][1])
    img=recolor(img,scheme)
    pre=tail[:q].replace(ustr(names[e['name']]),ustr(newname))
    out_m=[]; cur=img
    for k,(w,hh,ub,vb,_) in enumerate(mips):
        if k>0:
            ph,pw=cur.shape[:2]
            cur=cur[:ph//2*2,:pw//2*2].reshape(max(1,ph//2),2,max(1,pw//2),2,4).mean((1,3)) if ph>1 and pw>1 else cur
            if fmt==3: cur[...,3]=np.where(cur[...,3]>=128,255,0)
        out_m.append((w,hh,ub,vb,dxtnp.encode(cur[:hh,:w] if cur.shape[0]>=hh else cur,fmt)))
    return pre, cnt, out_m
# ---- run
bynm={}
for i,e in enumerate(E): bynm.setdefault(names[e['name']].lower(),[]).append(i)
result={}
for mat,(prefix,scheme) in jobs.items():
    if mat.lower() not in bynm: print('missing',mat); result[mat]=None; continue
    i=bynm[mat.lower()][0]
    r=clone(i,prefix,scheme,'root')
    result[mat]=OUT_PKG+'.'+onames[oexps[r-1][1]] if r>0 else None
# ---- write package
for a,b,o,n in list(oimps): nm(a);nm(b);nm(n)
NB=b''.join(cidx(len(x.encode('latin1'))+1)+x.encode('latin1')+b'\x00'+struct.pack('<I',0x70010) for x in onames)
pos=64+len(NB); data=b''; et=[]
for c,n,body,i in oexps:
    off=pos+len(data)
    if isinstance(body,tuple):
        props,pre,cnt,mips=body
        blob=props+pre+bytes([cnt])
        for (w,hh,ub,vb,md) in mips:
            head=off+len(blob)
            after=head+4+len(cidx(len(md)))+len(md)
            blob+=struct.pack('<i',after)+cidx(len(md))+md+struct.pack('<ii',w,hh)+bytes([ub,vb])
    else: blob=body
    et.append((c,n,off,len(blob))); data+=blob
ioff=pos+len(data)
IB=b''.join(cidx(nm(a))+cidx(nm(b))+struct.pack('<i',o)+cidx(nm(n)) for a,b,o,n in oimps)
assert pos==64+len(NB), 'names grew'
eoff=ioff+len(IB)
EB=b''.join(cidx(c)+cidx(0)+struct.pack('<i',0)+cidx(n)+struct.pack('<I',0xf0004)+cidx(sz)+cidx(off) for c,n,off,sz in et)
# same version/licensee as the source: the copied bodies were serialized for it
hdr=struct.pack('<IHHI',0x9E2A83C1,*struct.unpack_from('<HH',src,4),1)+struct.pack('<6I',len(onames),64,len(et),eoff,len(oimps),ioff)+uuid.uuid4().bytes+struct.pack('<iII',1,len(et),len(onames))
pkg=hdr+NB+data+IB+EB
h2,n2,i2,e2=parse(pkg); assert len(e2)==len(et)
fn=OUT
k=sum(ord(ch) for ch in os.path.basename(fn).lower())&0xff
open(fn,'wb').write('Lineage2Ver121'.encode('utf-16-le')+(np.frombuffer(pkg,np.uint8)^k).tobytes())
json.dump(result,open(fn+'.map.json','w'),indent=0)
print('exports',len(et),'imports',len(oimps),'size',len(pkg))
