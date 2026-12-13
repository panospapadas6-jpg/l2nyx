"""L2Nyx: gives Weapongrp records the hero (Infinity) weapon glow: the effect string and its placement numbers
are copied from the retail Infinity record of the same weapon type. usage: apply_hero_glow.py (edits out/Weapongrp.dat)"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from struct_reader import split
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
HERO = {90000: 6611, 90001: 6617, 90002: 6611, 90003: 6612, 90004: 6621, 90005: 6613, 90006: 6618, 90007: 6614,
        90008: 6619, 90009: 6615, 90010: 6616, 90011: 9388, 90012: 9389, 90013: 9390, 90014: 6620}
SRC = os.environ.get('SHAPE_SRC', os.path.join(HERE, 'rt_Weapongrp.dat'))
el = ET.parse(os.path.join(HERE, 'weapongrp_gf.xml')).getroot()
def U(s): b = s.encode('utf-16-le'); return struct.pack('<I', len(b)) + b
def spots(rec, text, after):
    """(start, end) of every string that starts with text, the end taking in the next `after` bytes"""
    out = []; q = 0; pre = text.encode('utf-16-le')
    while q + 4 <= len(rec):
        L = struct.unpack_from('<I', rec, q)[0]
        if 8 <= L < 400 and L % 2 == 0 and rec[q + 4:q + 4 + len(pre)] == pre:
            out.append((q, q + 4 + L + after)); q += 4 + L; continue
        q += 1
    return out
src = open(SRC, 'rb').read(); retail = {f['object_id']: src[s:e] for s, e, f in split(src, el)[0]}
p = os.path.join(HERE, 'out', 'Weapongrp.dat'); d = open(p, 'rb').read()
recs, end = split(d, el); out = d[:recs[0][0]]; n = 0
for st, en, f in recs:
    r = d[st:en]; hero = HERO.get(f['object_id'])
    if hero:
        h = retail[hero]
        def block(rec, meshes):
            """effA(/effB), junk1A(/B), rangeA(/B), junk2A(/B): from the first effect string to the last junk2 float"""
            e0 = spots(rec, 'LineageEffect.', 0)[0][0]
            r1 = spots(rec, 'LineageWeapons.rangesample', 0)[-1][1]
            return e0, r1 + 24 * meshes
        m = f['wp_mesh']
        a0, a1 = block(r, m); b0, b1 = block(h, m)
        r = r[:a0] + h[b0:b1] + r[a1:]
        n += 1
    out += r
out += d[end:]
assert split(out, el)[1] == len(out) - (len(d) - end)
open(p, 'wb').write(out); print('hero glow', n)
