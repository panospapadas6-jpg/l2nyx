import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l2dat import R, w_u32
HERE = os.path.dirname(os.path.abspath(__file__))
DEC = os.path.join(HERE, '..', 'patch', 'dec')
MOR = os.path.join(HERE, '..', 'dat')
OUT = os.path.join(HERE, 'out')

def split_skillname(d):
    n = struct.unpack_from('<I', d, 0)[0]; r = R(d, 4); recs = []
    for _ in range(n):
        st = r.p; sid = r.u32(); lvl = r.u32(); r.ascf(); r.ascf(); r.ascf(); r.ascf()
        recs.append(((sid, lvl), d[st:r.p]))
    return recs, r.p

import xml.etree.ElementTree as ET
from struct_reader import split as ssplit
SKILLGRP_GF = ET.parse(os.path.join(HERE, 'skillgrp_gf.xml')).getroot()

def split_skillgrp(d):
    recs, end = ssplit(d, SKILLGRP_GF)
    return [((f['skill_id'], f['skill_level']), d[st:en]) for st, en, f in recs], end

def merge(fname, splitter, mor_file):
    d = open(os.path.join(DEC, fname), 'rb').read()
    recs, end = splitter(d)
    assert end == len(d) - 13, (fname, end, len(d))
    m = open(os.path.join(MOR, mor_file), 'rb').read()
    mrecs, mend = splitter(m)
    OURS = {13100, 13150, 13151, 13152, 13153, 13154, 13155, 13156, 13157, 13160, 13161, 13162}
    ours = [(k, v) for k, v in mrecs if k[0] in OURS]
    allr = dict(recs); allr.update(ours)
    # L2Nyx armor set skills: a retail passive set skill record with our id, name and description
    import json
    extra = json.load(open(os.path.join(HERE, 'set_skills.json')))
    from l2dat import w_ascf
    for sid, (name, desc) in extra.items():
        sid = int(sid)
        if fname.startswith('SkillName'):
            allr[(sid, 1)] = w_u32(sid) + w_u32(1) + w_ascf(name) + w_ascf(desc) + w_ascf('') + w_ascf('')
        else:
            base = bytearray(allr[(3006, 1)] if (3006, 1) in allr else allr[(8302, 1)])
            struct.pack_into('<II', base, 0, sid, 1)
            allr[(sid, 1)] = bytes(base)
    keys = sorted(allr)
    out = w_u32(len(keys)) + b''.join(allr[k] for k in keys) + d[-13:]
    r2, e2 = splitter(out); assert e2 == len(out) - 13
    open(os.path.join(OUT, fname), 'wb').write(out)
    print(fname, 'retail', len(recs), 'ours', len(ours), sorted(set(k[0] for k, _ in ours)))

merge('SkillName-e.dat', split_skillname, 'skillname.new.raw')
merge('Skillgrp.dat', split_skillgrp, 'skillgrp.new.raw')
