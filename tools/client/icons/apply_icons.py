"""Points the Titanium/Dread records of out/*grp.dat at the L2NyxIcon package (plan.json from make_icons.py)."""
import sys,json,struct,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from struct_reader import load_structure, split
import xml.etree.ElementTree as ET
HERE=os.path.dirname(os.path.abspath(__file__))
XS='/tmp/claude-0/s/607954101099/scratchpad/ext/L2ClientDat/dist/data/structure/dats/'
plan={int(k):{int(j):v for j,v in d.items()} for k,d in json.load(open(sys.argv[1])).items()}
def U(s): b=s.encode('utf-16-le'); return struct.pack('<I',len(b))+b
for fn,el in [('Weapongrp.dat',ET.parse(os.path.join(HERE,'weapongrp_gf.xml')).getroot()),('Armorgrp.dat',load_structure(XS+'armorgrp.xml','Epilogue'))]:
    p=os.path.join(HERE,'out',fn); d=open(p,'rb').read()
    recs,end=split(d,el)
    out=d[:recs[0][0]]; n=0
    for st,en,f in recs:
        r=d[st:en]
        for j,(old,new) in plan.get(f['object_id'],{}).items():
            a=U(old); assert a in r,(f['object_id'],old)
            r=r.replace(a,U(new),1); n+=1
        out+=r
    out+=d[end:]
    assert split(out,el)[1]==len(out)-(len(d)-end)
    open(p,'wb').write(out); print(fn,n)
