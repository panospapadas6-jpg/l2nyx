"""Builds the L2Nyx client files (decoded) from the retail English Gracia Final system.

Inputs: retail decoded dats in ../patch/dec, L2Nyx catalog (server item names), Morpheus-patched skill dats (only our
own skill records 13100-13199 are taken from them).
Outputs (decoded, still to be encoded with l2encdec -p 413): out/*.dat, out/L2.ini
"""
import csv
import json
import os
import struct
import sys
import copy

sys.path.insert(0, os.path.dirname(__file__))
from l2dat import parse_itemname, itemname_record, w_u32
from struct_reader import load_structure, split

HERE = os.path.dirname(os.path.abspath(__file__))
DEC = os.path.join(HERE, '..', 'patch', 'dec')
CAT = '/home/claude/l2nyx/l2jfree-datapack/catalog'
XS = '/tmp/claude-0/s/607954101099/scratchpad/ext/L2ClientDat/dist/data/structure/dats/'
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

FOOTER_LEN = 13  # "\x0cSafePackage\x00"

# ---------------------------------------------------------------- server names
names = {}
for f in ('weapon_template.csv', 'armor_template.csv', 'etc_item_template.csv', 'custom_etc_item_template.csv'):
    for r in csv.reader(open(os.path.join(CAT, f))):
        try:
            names[int(r[0])] = r[1] if f in ('weapon_template.csv', 'armor_template.csv') else r[2]
        except (ValueError, IndexError):
            pass

equip = {int(k): v[1] for k, v in json.load(open(os.path.join(HERE, 'equip_map.json'))).items()}

ETC_BASE = {
    50000: 1869, 50001: 1873, 50002: 1874, 50003: 1875, 50004: 1877, 50005: 1876, 50006: 1877, 50007: 1874,
    50008: 1870, 50009: 1875, 50010: 8176,
    50020: 8751, 50021: 8752, 50023: 8752, 50024: 9627, 50033: 6622,
    50100: 1880, 50101: 1886, 50102: 1893, 50103: 1887, 50104: 1890, 50105: 1890, 50106: 1883, 50107: 1880,
    50108: 1888, 50109: 9627, 50110: 1895,
    80251: 1566, 96001: 9898, 99948: 6392, 99991: 6622,
}
DESC = {
    50024: 'Material for Titanium weapons. Made by the Special Craft Blacksmith.',
    50109: 'Material for Unique weapons. Made by the Special Craft Blacksmith.',
    80251: 'Double-click to open. Contains Silver, Blue Eva and other rewards of the farm zone.',
    96001: 'Double-click: the clan leader learns every clan skill at its highest level.',
    99948: 'Reward for a kill in an event. Exchange it at the FvP Merchant and the Blacksmith.',
    99991: 'Double-click: your current class goes straight to level 85.',
}
for i in list(range(50000, 50011)):
    DESC.setdefault(i, 'Ore of the farm zones. The Special Craft Blacksmith smelts 100 of them into a bar.')
for i in list(range(50100, 50111)):
    DESC.setdefault(i, 'Bar made by the Special Craft Blacksmith. Material for runes.')
for i in (50020, 50021, 50023, 50033):
    DESC.setdefault(i, 'Essence dropped in the farm zones.')
RENAME = {4356: 'Gold', 4357: 'Silver'}
# L2Nyx: tooltips of the Titanium/Dread items (weapon texts as on L2Morpheus, armor set bonuses)
DESC.update({int(k): v for k, v in json.load(open(os.path.join(HERE, 'item_desc.json'))).items()})


def footer(data):
    return data[-FOOTER_LEN:]


# ---------------------------------------------------------------- ItemName-e
def build_itemname():
    d = open(os.path.join(DEC, 'ItemName-e.dat'), 'rb').read()
    recs, end = parse_itemname(d)
    by_id = {r[0]: d[r[4]:r[5]] for r in recs}
    for iid, nm in RENAME.items():
        r = [x for x in recs if x[0] == iid][0]
        by_id[iid] = itemname_record(iid, nm, r[3], r[2])
    for iid in list(ETC_BASE) + list(equip):
        nm = names.get(iid, 'Item %d' % iid)
        by_id[iid] = itemname_record(iid, nm, DESC.get(iid, ''))
    ids = sorted(by_id)
    out = w_u32(len(ids)) + b''.join(by_id[i] for i in ids) + footer(d)
    open(os.path.join(OUT, 'ItemName-e.dat'), 'wb').write(out)
    return len(ids)


# ---------------------------------------------------------------- grps
def build_grp(fname, xml, pattern, clones, struct_override=None):
    d = open(os.path.join(DEC, fname), 'rb').read()
    el = struct_override if struct_override is not None else load_structure(XS + xml, pattern)
    recs, end = split(d, el)
    by_id = {}
    for st, en, f in recs:
        by_id[f['object_id']] = d[st:en]
    added = 0
    for new_id, base in clones.items():
        if base not in by_id:
            print('  no base', base, 'for', new_id)
            continue
        rec = bytearray(by_id[base])
        struct.pack_into('<I', rec, 4, new_id)
        by_id[new_id] = bytes(rec)
        added += 1
    ids = sorted(by_id)
    out = w_u32(len(ids)) + b''.join(by_id[i] for i in ids) + footer(d)
    open(os.path.join(OUT, fname), 'wb').write(out)
    # verify
    r2, e2 = split(out, el)
    assert len(r2) == len(ids) and e2 == len(out) - FOOTER_LEN, fname
    return added


def main():
    print('ItemName-e records', build_itemname())
    print('EtcItemgrp added', build_grp('EtcItemgrp.dat', 'etcitemgrp.xml', 'Epilogue', ETC_BASE))
    SIGILS = (80230, 90016)  # sigils are armor in GF
    arm = {i: b for i, b in equip.items() if 71000 <= i < 72000 or i in SIGILS}
    print('Armorgrp added', build_grp('Armorgrp.dat', 'armorgrp.xml', 'Epilogue', arm))
    import xml.etree.ElementTree as ET
    wel = ET.parse(os.path.join(HERE, 'weapongrp_gf.xml')).getroot()
    wep = {i: b for i, b in equip.items() if not (71000 <= i < 72000 or i in SIGILS)}
    print('Weapongrp added', build_grp('Weapongrp.dat', 'weapongrp.xml', None, wep, wel))


if __name__ == '__main__':
    main()
