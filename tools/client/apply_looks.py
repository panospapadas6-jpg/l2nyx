"""L2Nyx: points Weapongrp records at other meshes/materials/icons.

usage: apply_looks.py looks.json  (edits out/Weapongrp.dat)
looks.json: {"<item id>": {"mesh": "<pkg.mesh>", "tex": ["<pkg.material>", ...], "icon": "<pkg.icon>" (optional)}}
Every weapon mesh string of the record becomes "mesh", the material strings after each mesh take "tex" in turn,
and the icons become "icon"."""
import json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from struct_reader import split
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
LOOKS = {int(k): v for k, v in json.load(open(sys.argv[1])).items()}
MESH_PKGS = ('LineageWeapons', 'Lineage2WeaponAmon', 'EisenAegisWeapons')
TEX_PKGS = ('LineageWeaponsTex', 'L2NyxWeaponTex', 'L2NyxDreadTex', 'AmonTextures', 'EisenAegisWeapons')
el = ET.parse(os.path.join(HERE, 'weapongrp_gf.xml')).getroot()
def U(s): b = s.encode('utf-16-le'); return struct.pack('<I', len(b)) + b
p = os.path.join(HERE, 'out', 'Weapongrp.dat'); d = open(p, 'rb').read()
recs, end = split(d, el); out = d[:recs[0][0]]; n = 0
for st, en, f in recs:
    r = d[st:en]; look = LOOKS.get(f['object_id'])
    if look:
        b = bytearray(); q = 0; ti = 0
        while q < len(r):
            if q + 4 <= len(r):
                L = struct.unpack_from('<I', r, q)[0]
                if 8 <= L < 400 and L % 2 == 0 and q + 4 + L <= len(r):
                    try: s = r[q + 4:q + 4 + L].decode('utf-16-le')
                    except UnicodeDecodeError: s = None
                    if s and re.fullmatch(r'[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+', s):
                        pk = s.split('.')[0]; new = None
                        if pk in MESH_PKGS and s.endswith(('_wp', '_drop')) and 'rangesample' not in s and pk in MESH_PKGS[:1] + MESH_PKGS[1:] and not s.split('.')[-1].endswith(('_t00', '_t01')) and (pk != 'EisenAegisWeapons' or '_m00' in s):
                            new = look['mesh']; ti = 0
                        elif pk in TEX_PKGS:
                            new = look['tex'][ti % len(look['tex'])]; ti += 1
                        elif pk in ('L2NyxIcon', 'icon') or '.Icons.' in s:
                            new = look.get('icon')
                        if new:
                            b += U(new); q += 4 + L; continue
            b.append(r[q]); q += 1
        r = bytes(b); n += 1
    out += r
out += d[end:]
assert split(out, el)[1] == len(out) - (len(d) - end)
open(p, 'wb').write(out); print('looks', n)
