import sys,struct,json,os,uuid
sys.path.insert(0,'.')
from ue2 import *; from tex import props; from dxt import enc_dxt1
from PIL import Image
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
d=open('icon.dec','rb').read()
h,n,i,e=parse(d)
tx=[y for y in e if n[y['name']][0]=='weapon_vesper_cutter_i00'][0]
T=d[tx['off']:tx['off']+tx['size']]
tname=b'weapon_vesper_cutter_i00\x00'
ns=T.find(bytes([len(tname)])+tname)
pre=T[:ns]; k=T.find(b'mFactor;result.w=a1.w*a2.w;')+27
mid=T[ns+1+len(tname):k+6]   # through mip count
assert T[k+5]==1
names=[n[j] for j in range(20)]
assert [x[0] for x in names][:3]==['InternalTime','None','UBits']
files=sorted(f[:-4] for f in os.listdir('new'))
first=len(names)
for f in files: names.append((f,0x70010))
def namebytes():
    o=b''
    for s,fl in names:
        sb=s.encode('latin1')+b'\x00'
        o+=cidx(len(sb))+sb+struct.pack('<I',fl)
    return o
NB=namebytes()
noff=64
data=b''; exps=[]
pos=noff+len(NB)
for j,f in enumerate(files):
    im=Image.open(f'new/{f}.png').convert('RGB')
    px=[[im.getpixel((x,y)) for x in range(32)] for y in range(32)]
    dx=enc_dxt1(px,32,32); assert len(dx)==512
    nb=f.encode('latin1')+b'\x00'
    head=pre+bytes([len(nb)])+nb+mid
    off=pos+len(data)
    skip=off+len(head)+4+2+512
    body=head+struct.pack('<i',skip)+cidx(512)+dx+struct.pack('<ii',32,32)+bytes([5,5])
    exps.append((first+j,off,len(body)))
    data+=body
ioff=pos+len(data)
imps=b''
for x in i:
    imps+=cidx(x['cpkg'])+cidx(x['cname'])+struct.pack('<i',x['pkg'])+cidx(x['name'])
eoff=ioff+len(imps)
et=b''
for nm,off,sz in exps:
    et+=cidx(-2)+cidx(0)+struct.pack('<i',0)+cidx(nm)+struct.pack('<I',0xf0004)+cidx(sz)+cidx(off)
hdr=struct.pack('<IHHI',0x9E2A83C1,123,37,1)+struct.pack('<6I',len(names),noff,len(exps),eoff,len(i),ioff)
hdr+=uuid.uuid4().bytes+struct.pack('<iII',1,len(exps),len(names))
assert len(hdr)==64
pkg=hdr+NB+data+imps+et
# verify parse
h2,n2,i2,e2=parse(pkg)
assert len(e2)==len(files)
for x in e2: props(pkg,x['off'],n2)
fn='L2NyxIcon.utx'
k=sum(ord(c) for c in fn.lower())&0xff
open(fn,'wb').write('Lineage2Ver121'.encode('utf-16-le')+bytes(b^k for b in pkg))
print('ok',len(files),os.path.getsize(fn))
