"""Points the Titanium/Dread weapon records at the recolored materials of L2NyxWeaponTex (map json from wtex_build.py)."""
import sys,json,struct,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from struct_reader import split
import xml.etree.ElementTree as ET
HERE=os.path.dirname(os.path.abspath(__file__))
mp=json.load(open(sys.argv[1]))
IDS=set(range(80175,80191))|{80232}|set(range(90000,90018))
def U(s): b=s.encode('utf-16-le'); return struct.pack('<I',len(b))+b
el=ET.parse(os.path.join(HERE,'weapongrp_gf.xml')).getroot()
p=os.path.join(HERE,'out','Weapongrp.dat'); d=open(p,'rb').read()
recs,end=split(d,el); out=d[:recs[0][0]]; n=0
for st,en,f in recs:
    r=d[st:en]
    if f['object_id'] in IDS:
        for mat,new in mp.items():
            a=U('LineageWeaponsTex.'+mat)
            if new and a in r: n+=r.count(a); r=r.replace(a,U(new))
    out+=r
out+=d[end:]
assert split(out,el)[1]==len(out)-(len(d)-end)
open(p,'wb').write(out); print('material refs',n)
