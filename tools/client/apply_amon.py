"""L2Nyx test: Dread weapons with the meshes and materials of the Amon Weapons pack (Lineage2WeaponAmon.ukx, AmonTextures.utx)."""
import os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from struct_reader import split
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
A = 'Lineage2WeaponAmon.'; T = 'AmonTextures.'
LOOK = {90000: ('R97_acris_m00_wp', 'R97_acris_sh'), 90002: ('R97_fiera_m00_wp', 'R97_fiera_t20_fb'),
        90003: ('R97_IgusBlade_m00_wp', 'R97_IgusBlade_t20_fb'), 90004: ('R97_callier_m00_wp', 'R97_callier_t20_fb'),
        90001: ('R97_fetron_m00_wp', 'R97_fetron_t20_fb'), 90007: ('R97_flugel_m00_wp', 'R97_flugel_t20_fb'),
        90010: ('R97_naksian_m00_wp', 'R97_naksian_t20_fb'), 90005: ('R97_rufen_m00_wp', 'R97_rufen_t20_fb'),
        90008: ('R95_castron_m00_wp', 'R95_castron_t20_fb', 'R95_castron_m00_drop'),
        90009: ('R97_ThirdeyeHammer_m00_wp', 'R97_ThirdeyeHammer_t20_fb'), 90011: ('R95_ninfea_m02_wp', 'R95_ninfea_fb'),
        90012: ('R95_bauen_m00_wp', 'R95_bauen_fb'), 90013: ('R97_grafe_m00_wp', 'R97_grafe_t20_fb'),
        90006: ('R97_durga_m00_wp', 'R97_durga_t20_fb')}
el = ET.parse(os.path.join(HERE, 'weapongrp_gf.xml')).getroot()
def U(s): b = s.encode('utf-16-le'); return struct.pack('<I', len(b)) + b
p = os.path.join(HERE, 'out', 'Weapongrp.dat'); d = open(p, 'rb').read()
recs, end = split(d, el); out = d[:recs[0][0]]; n = 0
for st, en, f in recs:
    r = d[st:en]; iid = f['object_id']
    if iid in LOOK:
        look = LOOK[iid]; mesh, tex = look[0], look[1]; drop = look[2] if len(look) > 2 else mesh
        b = bytearray(); q = 0; seen_drop = set()
        while q < len(r):
            if q + 4 <= len(r):
                L = struct.unpack_from('<I', r, q)[0]
                if 8 <= L < 400 and L % 2 == 0 and q + 4 + L <= len(r):
                    try: s = r[q + 4:q + 4 + L].decode('utf-16-le')
                    except UnicodeDecodeError: s = None
                    if s and re.fullmatch(r'[A-Za-z0-9_]+\.[A-Za-z0-9_]+', s):
                        pk, nm = s.split('.')
                        new = None
                        if pk == 'LineageWeapons' and nm != 'rangesample':
                            new = A + mesh
                        elif pk in ('LineageWeaponsTex', 'L2NyxWeaponTex'):
                            new = T + tex
                        if new:
                            b += U(new); q += 4 + L; continue
            b.append(r[q]); q += 1
        r = bytes(b); n += 1
    out += r
out += d[end:]
assert split(out, el)[1] == len(out) - (len(d) - end)
open(p, 'wb').write(out); print('amon looks', n)
