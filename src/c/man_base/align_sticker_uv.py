import os
from pathlib import Path
from struct import unpack_from, pack_into
import shutil

root = Path(os.environ['STOCK'])
mod = Path('Project/sticker_wiper_man')
stock = Path(os.environ['STOCK'])
stage = Path('work/door_sticker_overrides')
stage.mkdir(exist_ok=True)
asset = Path('vehicle/bus/man_lions_uk/accessory')
stock_sticker = Path('vehicle/bus/man_lions_24/accessory/warnsticker/standard_121h4')
uk_sticker = asset / 'warnsticker/standard_121h4_uk'

def put(path, data):
    dst = stage / path
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)

def pieces(data):
    h = unpack_from('<28I', data)
    assert data[:4] == b'\x15gmP'
    return [unpack_from('<25i', data, h[21]+100*i) for i in range(h[1])]

for name, mat, expected in (
    ('int_display/digital_int_uk.pmg', 1, 8),
    ('f_mirror/camera_plastic_int_uk.pmg', 9, 4),
):
    path = asset / name
    data = bytearray((mod / path).read_bytes())
    piece, = [part for part in pieces(data) if part[4] == mat]
    assert piece[1] == expected and piece[3] == 1
    for i in range(expected):
        offset = piece[18] + i*piece[15]
        u, = unpack_from('<f', data, offset)
        assert 1.99999 <= u <= 3.00001
        pack_into('<f', data, offset, 5-u)
    put(path, data)

data = bytearray((stock / stock_sticker.with_suffix('.pmg')).read_bytes())
piece, = pieces(data)
assert piece[:2] == (18,12) and piece[15] == 36 and piece[21] == -1
for i in range(12):
    for field in (16,17):
        offset = piece[field] + i*piece[15]
        value, = unpack_from('<f',data,offset)
        pack_into('<f',data,offset,-value)
for i in range(0,12,4):
    offsets = [piece[18] + j*piece[15] + 4 for j in range(i,i+4)]
    values = [unpack_from('<f',data,offset)[0] for offset in offsets]
    for offset,value in zip(offsets,values):
        pack_into('<f',data,offset,min(values)+max(values)-value)
for i in range(0,18,3):
    offset = piece[24]+2*i
    a,b,c = unpack_from('<3H',data,offset)
    pack_into('<3H',data,offset,a,c,b)
header = unpack_from('<28I',data)
for center, low, high in ((32,48,60),(header[21]+20,header[21]+36,header[21]+48)):
    x, = unpack_from('<f',data,center)
    l, = unpack_from('<f',data,low)
    h, = unpack_from('<f',data,high)
    pack_into('<f',data,center,-x)
    pack_into('<f',data,low,-h)
    pack_into('<f',data,high,-l)
put(uk_sticker.with_suffix('.pmg'), data)
put(uk_sticker.with_suffix('.pmd'), (stock / stock_sticker.with_suffix('.pmd')).read_bytes())

relative = 'accessory/warnsticker/dead_angle_warning_121h4.sii'
for ns in ('man.lions_uk','man.lions_24'):
    path = Path('def/vehicle/bus') / ns / relative
    if ns == 'man.lions_24':
        data = (stock / path).read_bytes()
        data = data.replace(b'daw_121h4.man.lions_24.',b'daw_121h4_uk.man.lions_24.')
        data = data.replace(b'"121h4.man.lions_24.cabin"',b'"121h4_uk.man.lions_24.cabin"')
        path = path.with_stem(path.stem + '_uk')
    else:
        data = (mod / path).read_bytes()
    old_ref = b'/' + stock_sticker.with_suffix('.pmd').as_posix().encode()
    assert data.count(old_ref) == 1
    put(path, data.replace(old_ref,b'/' + uk_sticker.with_suffix('.pmd').as_posix().encode()))

