"""Minimal readers/writers for decoded Lineage 2 (GF) .dat records."""
import struct


def read_compact(d, p):
    b = d[p]; p += 1
    neg = b & 0x80
    v = b & 0x3f
    if b & 0x40:
        shift = 6
        while True:
            b = d[p]; p += 1
            v |= (b & 0x7f) << shift
            shift += 7
            if not b & 0x80:
                break
    return (-v if neg else v), p


def write_compact(v):
    neg = v < 0
    v = abs(v)
    out = bytearray()
    b = v & 0x3f
    if neg:
        b |= 0x80
    v >>= 6
    if v:
        b |= 0x40
    out.append(b)
    while v:
        b = v & 0x7f
        v >>= 7
        if v:
            b |= 0x80
        out.append(b)
    return bytes(out)


class R:
    def __init__(s, d, p=0):
        s.d = d
        s.p = p

    def u32(s):
        v = struct.unpack_from('<I', s.d, s.p)[0]; s.p += 4; return v

    def i32(s):
        v = struct.unpack_from('<i', s.d, s.p)[0]; s.p += 4; return v

    def f32(s):
        v = struct.unpack_from('<f', s.d, s.p)[0]; s.p += 4; return v

    def uni(s):
        n = s.u32()
        v = s.d[s.p:s.p + n].decode('utf-16-le'); s.p += n
        return v

    def ascf(s):
        n, s.p = read_compact(s.d, s.p)
        if n == 0:
            return ''
        if n < 0:
            n = -n
            v = s.d[s.p:s.p + 2 * n].decode('utf-16-le'); s.p += 2 * n
        else:
            v = s.d[s.p:s.p + n].decode('latin-1'); s.p += n
        return v.rstrip('\x00')


def w_u32(v):
    return struct.pack('<I', v & 0xffffffff)


def w_uni(text):
    b = text.encode('utf-16-le')
    return w_u32(len(b)) + b


def w_ascf(text):
    if text == '':
        return b'\x00'
    try:
        b = text.encode('ascii') + b'\x00'
        return write_compact(len(b)) + b
    except UnicodeEncodeError:
        b = text.encode('utf-16-le') + b'\x00\x00'
        return write_compact(-(len(b) // 2)) + b


def parse_itemname(d):
    """GF ItemName-e: returns list of (id, start, end) and dict id->(name, add, desc)."""
    import struct
    n = struct.unpack_from('<I', d, 0)[0]
    r = R(d, 4)
    recs = []
    for _ in range(n):
        st = r.p
        iid = r.u32(); name = r.uni(); add = r.uni(); desc = r.ascf()
        r.i32()
        r.u32(); b = r.u32()
        for _ in range(b): r.uni()
        r.ascf()
        r.u32(); c = r.u32()
        for _ in range(c): r.uni()
        r.ascf()
        r.p += 9
        r.u32(); r.ascf(); r.u32()
        recs.append((iid, name.rstrip('\x00'), add.rstrip('\x00'), desc, st, r.p))
    return recs, r.p


def itemname_record(iid, name, desc='', add=''):
    """A record with no set data, like most etc items."""
    out = w_u32(iid) + w_uni(name) + w_uni(add) + w_ascf(desc)
    out += b'\xff\xff\xff\xff' + b'\x00' * 8 + b'\x00' + b'\x00' * 8 + b'\x00' + b'\x00' * 9 + b'\x00' * 4 + b'\x00' + w_u32(1)
    return out


def split_grp(d, tag, known_ids):
    """Record offsets of a GF *grp.dat: every record starts with u32 tag, u32 id."""
    import struct, re
    n = struct.unpack_from('<I', d, 0)[0]
    pat = re.compile(re.escape(struct.pack('<I', tag)), re.S)
    offs = []
    expect = 4
    # walk: each record starts where the previous ended; find the first candidate >= expect
    cands = [m.start() for m in pat.finditer(d) if m.start() >= 4 and struct.unpack_from('<I', d, m.start() + 4)[0] in known_ids]
    cands = [c for c in cands if c % 1 == 0]
    return n, cands
