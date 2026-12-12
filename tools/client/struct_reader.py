"""Reads L2ClientDat structure XML (dist/data/structure/dats/*.xml) and splits a decoded .dat into records."""
import os
import struct
import xml.etree.ElementTree as ET
from l2dat import read_compact

SIZES = {'UINT': 4, 'INT': 4, 'FLOAT': 4, 'UCHAR': 1, 'UBYTE': 1, 'SHORT': 2, 'USHORT': 2, 'LONG': 8, 'MAP_INT': 4,
         'RGBA': 4, 'RGB_TEST': 4}


class Reader:
    def __init__(self, data):
        self.d = data
        self.p = 0

    def read(self, kind):
        d = self.d
        if kind in ('UINT', 'MAP_INT'):
            v = struct.unpack_from('<I', d, self.p)[0]; self.p += 4; return v
        if kind == 'INT':
            v = struct.unpack_from('<i', d, self.p)[0]; self.p += 4; return v
        if kind == 'FLOAT':
            v = struct.unpack_from('<f', d, self.p)[0]; self.p += 4; return v
        if kind in ('UCHAR', 'UBYTE'):
            v = d[self.p]; self.p += 1; return v
        if kind in ('SHORT', 'USHORT'):
            v = struct.unpack_from('<h' if kind == 'SHORT' else '<H', d, self.p)[0]; self.p += 2; return v
        if kind == 'LONG':
            v = struct.unpack_from('<q', d, self.p)[0]; self.p += 8; return v
        if kind == 'UNICODE':
            n = struct.unpack_from('<I', d, self.p)[0]; self.p += 4
            v = d[self.p:self.p + n].decode('utf-16-le', 'replace'); self.p += n; return v
        if kind == 'CNTR':
            v, self.p = read_compact(d, self.p); return v
        if kind == 'ASCF':
            n, self.p = read_compact(d, self.p)
            if n == 0:
                return ''
            if n < 0:
                v = d[self.p:self.p - 2 * n].decode('utf-16-le', 'replace'); self.p += -2 * n
            else:
                v = d[self.p:self.p + n].decode('latin-1'); self.p += n
            return v
        if kind in SIZES:
            self.p += SIZES[kind]; return None
        raise ValueError('reader ' + kind)


def load_structure(xml_path, pattern):
    root = ET.parse(xml_path).getroot()
    for f in root.findall('file'):
        if f.get('pattern') == pattern:
            return f
    raise KeyError(pattern)


DEFS = {}
for _d in ET.parse(os.environ.get('L2CLIENTDAT', '/tmp/claude-0/s/607954101099/scratchpad/ext/L2ClientDat') + '/dist/data/definitions.xml').getroot():
    DEFS[_d.get('name')] = _d


def _walk(el, rd, ctx):
    for ch in el:
        tag = ch.tag
        if tag == 'node' and ch.get('reader') in DEFS:
            _walk(DEFS[ch.get('reader')], rd, ctx)
        elif tag == 'node':
            ctx[ch.get('name')] = rd.read(ch.get('reader'))
        elif tag == 'wrapper':
            _walk(ch, rd, ctx)
        elif tag == 'for':
            size = ch.get('size')
            n = ctx[size[1:]] if size.startswith('#') else int(size)
            for _ in range(n):
                _walk(ch, rd, ctx)
        elif tag == 'if':
            param = ch.get('param')
            v = ctx.get(param[1:]) if param.startswith('#') else None
            if str(v) == ch.get('val'):
                _walk(ch, rd, ctx)


def split(data, file_el):
    """Returns (records, end) with records = [(start, end, fields_of_first_level)]."""
    rd = Reader(data)
    head = list(file_el)
    ctx = {}
    recs = []
    for ch in head:
        if ch.tag == 'node':
            ctx[ch.get('name')] = rd.read(ch.get('reader'))
        elif ch.tag == 'for':
            n = ctx[ch.get('size')[1:]]
            for _ in range(n):
                st = rd.p
                c = {}
                _walk(ch, rd, c)
                recs.append((st, rd.p, c))
    return recs, rd.p
