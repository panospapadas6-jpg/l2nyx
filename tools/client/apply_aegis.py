"""L2Nyx test: Titanium weapons with the meshes, materials and icons of the Aegis pack (EisenAegisWeapons.u)."""
import json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from struct_reader import split
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
LOOKS = json.load(open(sys.argv[1]))
MAP = {80175: (82000, 82003), 80176: (82001, 82004), 80177: (82001,), 80178: (82000,), 80179: (82002,),
       80180: (82008,), 80181: (82009,), 80182: (82011,), 80183: (82012,), 80184: (82007,), 80185: (82010,),
       80186: (82006,), 80187: (82013,), 80188: (82015,), 80189: (82014,), 80190: (82016,), 80232: (82017,)}
el = ET.parse(os.path.join(HERE, 'weapongrp_gf.xml')).getroot()
def U(s): b = s.encode('utf-16-le'); return struct.pack('<I', len(b)) + b
p = os.path.join(HERE, 'out', 'Weapongrp.dat'); d = open(p, 'rb').read()
recs, end = split(d, el); out = d[:recs[0][0]]; n = 0
for st, en, f in recs:
    r = d[st:en]; iid = f['object_id']
    if iid in MAP:
        look = LOOKS[str(MAP[iid][0])]; icon = LOOKS[str(MAP[iid][-1])]['icon']
        b = bytearray(); q = 0; ti = 0
        while q < len(r):
            if q + 4 <= len(r):
                L = struct.unpack_from('<I', r, q)[0]
                if 8 <= L < 400 and L % 2 == 0 and q + 4 + L <= len(r):
                    try: s = r[q + 4:q + 4 + L].decode('utf-16-le')
                    except UnicodeDecodeError: s = None
                    if s and re.fullmatch(r'[A-Za-z0-9_]+\.[A-Za-z0-9_]+', s):
                        pk, nm = s.split('.'); new = None
                        if pk == 'LineageWeapons' and nm != 'rangesample':
                            new = look['mesh']; ti = 0
                        elif pk in ('LineageWeaponsTex', 'L2NyxWeaponTex'):
                            new = look['tex'][ti % len(look['tex'])]; ti += 1
                        elif pk in ('L2NyxIcon', 'icon'):
                            new = icon
                        if new:
                            b += U(new); q += 4 + L; continue
            b.append(r[q]); q += 1
        r = bytes(b); n += 1
    out += r
out += d[end:]
assert split(out, el)[1] == len(out) - (len(d) - end)
open(p, 'wb').write(out); print('aegis looks', n)
