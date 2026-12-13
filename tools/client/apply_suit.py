"""L2Nyx: every worn piece of the Dread armor shows the Aegis full-body suit of the wearer's race.

usage: apply_suit.py suit.json material_map.json  (edits out/Armorgrp.dat)
suit.json: {"<Race>": {"mesh": "<pkg.mesh>", "tex": ["<pkg.group.material>", ...]}} (from the pack's Armorgrp)
material_map.json: wtex_build map of the recolored suit materials (optional: "-" keeps the pack's own)."""
import json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from struct_reader import load_structure, split
HERE = os.path.dirname(os.path.abspath(__file__))
XS = os.environ.get('L2CLIENTDAT', '/tmp/claude-0/s/607954101099/scratchpad/ext/L2ClientDat/dist/data/structure/dats/')
SUIT = json.load(open(sys.argv[1]))
MAP = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] != '-' else {}
IDS = set(int(x) for x in os.environ['SUIT_IDS'].split(',')) if os.environ.get('SUIT_IDS') else set(range(71000, 71025))
el = load_structure(XS + 'armorgrp.xml', 'Epilogue')
def U(s): b = s.encode('utf-16-le'); return struct.pack('<I', len(b)) + b
def tex(t): return MAP.get(t.split('.')[-1], t)
p = os.path.join(HERE, 'out', 'Armorgrp.dat'); d = open(p, 'rb').read()
recs, end = split(d, el); out = d[:recs[0][0]]; n = 0
for st, en, f in recs:
    r = d[st:en]
    if f['object_id'] in IDS:
        b = bytearray(); q = 0; race = None; ti = 0
        while q < len(r):
            if q + 4 <= len(r):
                L = struct.unpack_from('<I', r, q)[0]
                if 8 <= L < 400 and L % 2 == 0 and q + 4 + L <= len(r):
                    try: s = r[q + 4:q + 4 + L].decode('utf-16-le')
                    except UnicodeDecodeError: s = None
                    if s and re.fullmatch(r'[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+', s):
                        pk, nm = s.split('.')[0], s.split('.')[-1]
                        m = re.match(r'([MF][A-Za-z]+?)_m\d', nm)
                        new = None
                        if pk not in ('dropitems', 'dropitemstex') and m and m.group(1) in SUIT and not re.search(r'_t\d', nm):
                            race = m.group(1); ti = 0; new = SUIT[race]['mesh']
                        elif race and (pk.startswith('L2NyxArm') or re.search(r'_t\d', nm)) and pk not in ('dropitems', 'dropitemstex'):
                            lst = SUIT[race]['tex']; new = tex(lst[ti % len(lst)]); ti += 1
                        if new:
                            b += U(new); q += 4 + L; continue
            b.append(r[q]); q += 1
        r = bytes(b); n += 1
    out += r
out += d[end:]
assert split(out, el)[1] == len(out) - (len(d) - end)
open(p, 'wb').write(out); print('suit records', n)
