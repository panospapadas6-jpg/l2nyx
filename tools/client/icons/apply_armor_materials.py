"""Points the Dread armor records (71001-71024) at the recolored race materials of L2NyxArm<Race>.utx (allmap.json)."""
import sys,json,struct,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from struct_reader import load_structure, split
HERE=os.path.dirname(os.path.abspath(__file__))
XS='/tmp/claude-0/s/607954101099/scratchpad/ext/L2ClientDat/dist/data/structure/dats/'
mp={k:{a.lower():b for a,b in v.items() if b} for k,v in json.load(open(sys.argv[1])).items()}
el=load_structure(XS+'armorgrp.xml','Epilogue')
p=os.path.join(HERE,'out','Armorgrp.dat'); d=open(p,'rb').read()
recs,end=split(d,el); out=d[:recs[0][0]]; n=0
for st,en,f in recs:
    r=d[st:en]
    if 71001<=f['object_id']<=71024:
        b=bytearray(); q=0
        while q<len(r):
            if q+4<=len(r):
                L=struct.unpack_from('<I',r,q)[0]
                if 8<=L<200 and L%2==0 and q+4+L<=len(r):
                    try: s=r[q+4:q+4+L].decode('utf-16-le')
                    except UnicodeDecodeError: s=None
                    if s and re.fullmatch(r'[A-Za-z]+\.[A-Za-z0-9_]+',s):
                        pk,mat=s.split('.'); new=mp.get(pk.lower(),{}).get(mat.lower())
                        if new:
                            e=new.encode('utf-16-le'); b+=struct.pack('<I',len(e))+e; q+=4+L; n+=1; continue
            b.append(r[q]); q+=1
        r=bytes(b)
    out+=r
out+=d[end:]
assert split(out,el)[1]==len(out)-(len(d)-end)
open(p,'wb').write(out); print('armor material refs',n)
