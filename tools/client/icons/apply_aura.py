"""L2Nyx aura accessory 99950: the Fairy Antennae record with our red aura material, placed on the chest."""
import sys,struct,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from struct_reader import load_structure, split
from l2dat import parse_itemname, itemname_record, w_u32
HERE=os.path.dirname(os.path.abspath(__file__))
XS='/tmp/claude-0/s/607954101099/scratchpad/ext/L2ClientDat/dist/data/structure/dats/'
AURA, BASE = 99950, 8189
MAT='L2NyxAura.nyxaura_Aura000_Shader'
def U(s): b=s.encode('utf-16-le'); return struct.pack('<I',len(b))+b
el=load_structure(XS+'armorgrp.xml','Epilogue')
p=os.path.join(HERE,'out','Armorgrp.dat'); d=open(p,'rb').read()
recs,end=split(d,el); by={f['object_id']:d[st:en] for st,en,f in recs}
r=bytearray(by[BASE]); struct.pack_into('<I',r,4,AURA)
r=bytes(r).replace(U('LineageAccessoryTex.hair_feeler_m000_a_t00'),U(MAT))
by[AURA]=r; ids=sorted(by)
out=w_u32(len(ids))+b''.join(by[i] for i in ids)+d[end:]
assert split(out,el)[1]==end+len(r) if AURA not in [f['object_id'] for _,_,f in recs] else True
open(p,'w+b').write(out)
p=os.path.join(HERE,'out','ItemName-e.dat'); d=open(p,'rb').read()
recs,end=parse_itemname(d); by={x[0]:d[x[4]:x[5]] for x in recs}
by[AURA]=itemname_record(AURA,'Nyx Aura','The aura of a whole armor set enchanted high enough.')
ids=sorted(by); open(p,'wb').write(w_u32(len(ids))+b''.join(by[i] for i in ids)+d[end:])
# chest position: Fairy Antennae meshes go down to the chest, cat ears back to retail
el2=load_structure(XS+'hairaccessorylocgrp.xml','ScionsOfDestiny')
d=bytearray(open(os.path.join(HERE,'..','patch','dec','Hairaccessorylocgrp.dat'),'rb').read())
DX=float(os.environ.get('AURA_DX','-2.5')); DY=float(os.environ.get('AURA_DY','0')); DZ=float(os.environ.get('AURA_DZ','0'))
for st,en,f in split(bytes(d),el2)[0]:
    if 'hair_feeler' in f['mesh_name'].lower():
        L=struct.unpack_from('<I',d,st)[0]; q=st+4+L
        for j in range((en-q)//24):
            for o,dv in ((0,DX),(4,DY),(8,DZ)):
                v=struct.unpack_from('<f',d,q+24*j+o)[0]; struct.pack_into('<f',d,q+24*j+o,v+dv)
open(os.path.join(HERE,'out','Hairaccessorylocgrp.dat'),'wb').write(bytes(d))
print('aura ok')
