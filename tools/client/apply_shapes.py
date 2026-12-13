"""L2Nyx: gives Weapongrp records another weapon's shape but keeps everything else of their own record.

Dread weapons are cloned from the Dynasty records (equip_map.json: enchant glow, grade, sounds), then this
swaps their meshes, textures and icons for the Infinity ones, so they look like Infinity without its hero
aura and show the normal enchant glow. usage: apply_shapes.py (edits out/Weapongrp.dat)"""
import os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from struct_reader import split
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
SHAPES = {90000: 6611, 90001: 6617, 90002: 6611, 90003: 6612, 90004: 6621, 90005: 6613, 90006: 6618,
          90007: 6614, 90008: 6619, 90009: 6615, 90010: 6616, 90011: 9388, 90012: 9389, 90013: 9390, 90014: 6620}
SRC = os.environ.get('SHAPE_SRC', os.path.join(HERE, 'rt_Weapongrp.dat'))  # decoded retail Weapongrp
el = ET.parse(os.path.join(HERE, 'weapongrp_gf.xml')).getroot()
PAT = re.compile(rb'(?:(?<=[\x00-\xff]{4}))')

def strings(rec):
    """(offset, end, text) of the length-prefixed UTF-16 strings that name a weapon mesh, texture or icon"""
    out = []; q = 0
    while q + 4 <= len(rec):
        L = struct.unpack_from('<I', rec, q)[0]
        if 8 <= L < 400 and L % 2 == 0 and q + 4 + L <= len(rec):
            try:
                s = rec[q + 4:q + 4 + L].decode('utf-16-le')
            except UnicodeDecodeError:
                s = None
            if s and re.fullmatch(r'(LineageWeapons|LineageWeaponsTex|icon)\.[A-Za-z0-9_]+', s) and 'rangesample' not in s:
                out.append((q, q + 4 + L, s)); q += 4 + L; continue
        q += 1
    return out

src = open(SRC, 'rb').read(); srecs, _ = split(src, el)
retail = {f['object_id']: src[s:e] for s, e, f in srecs}
p = os.path.join(HERE, 'out', 'Weapongrp.dat'); d = open(p, 'rb').read()
recs, end = split(d, el); out = d[:recs[0][0]]; n = 0
for st, en, f in recs:
    r = d[st:en]
    if f['object_id'] in SHAPES:
        mine = strings(r); theirs = [x[2] for x in strings(retail[SHAPES[f['object_id']]])]
        assert len(mine) == len(theirs), (f['object_id'], len(mine), len(theirs))
        b = bytearray(); last = 0
        for (q0, q1, _), s in zip(mine, theirs):
            e = s.encode('utf-16-le'); b += r[last:q0] + struct.pack('<I', len(e)) + e; last = q1
        r = bytes(b + r[last:]); n += 1
    out += r
out += d[end:]
assert split(out, el)[1] == len(out) - (len(d) - end)
open(p, 'wb').write(out); print('shapes', n)
