import os
import os
from pathlib import Path
import re
import shutil
import struct

project = Path('Project').resolve()
base = project / 'styled_man'
output = project / 'mirror_man'
stage = Path('work/mirror_man')
models = Path('vehicle/bus/man_lions_uk/interior/model')
assert not output.exists()
shutil.copytree(base, stage)

def clip(name):
    path = stage / models / f'{name}_uk.pma'
    data = bytearray(path.read_bytes())
    version, frames, flags, tracks = struct.unpack_from('<IHHI', data)
    times, ids, poses, movement, rotation = struct.unpack_from('<5I', data, 64)
    assert version == 5 and poses - ids == tracks
    assert movement - poses == frames * tracks * 56
    return path, data, frames, times, list(data[ids:poses]), poses, movement

model = stage / models / 'anim_uk.pmg'
mesh = bytearray(model.read_bytes())
piece_table = struct.unpack_from('<I', mesh, 84)[0]
left = clip('button_right_blinker')
right = clip('button_left_blinker')
assert left[4] == [38] and right[4] == [43]
assert all(c[1][12:20] == mesh[24:32] for c in (left, right))
piece = piece_table + 18 * 100
count, vertices, _, layers, material = struct.unpack_from('<5i', mesh, piece)
assert (count, vertices, layers, material) == (84, 56, 1, 18)
pos, _, uv, _, _, _, indices, weights, _ = struct.unpack_from('<9i', mesh, piece + 64)
next_pos = struct.unpack_from('<I', mesh, piece + 164)[0]
stride, remainder = divmod(next_pos - pos, vertices)
assert stride == 44 and remainder == 0
for c in (left, right):
    bone = c[4][0]
    slots = [j for j in range(vertices) if mesh[indices+j*stride] == bone
             and mesh[weights+j*stride:weights+j*stride+4] == bytes((255, 0, 0, 0))]
    assert len(slots) == 4
    offsets = [uv + slot * stride for slot in slots]
    us = [struct.unpack_from('<f', mesh, offset)[0] for offset in offsets]
    lo, hi = min(us), max(us)
    assert abs(hi - lo - .1) < .00001
    for offset, u in zip(offsets, us):
        struct.pack_into('<f', mesh, offset, lo + hi - u)
    assert (max(us) - min(us)) > 0
model.write_bytes(mesh)

path, data, frames, times, bones, poses, movement = clip('blinker_anim')
assert frames == 3 and bones == [31] and data[12:20] == mesh[24:32]
assert len(set(struct.unpack_from('<3f', data, times))) == 1
original = bytes(data)
data[poses:poses+56] = original[poses+112:movement]
data[poses+112:movement] = original[poses:poses+56]
assert data[poses+56:poses+112] == original[poses+56:poses+112]
assert data[:poses] == original[:poses] and data[movement:] == original[movement:]
path.write_bytes(data)

defs = stage / 'def/vehicle/bus'
animations = (defs / 'man.lions_uk/interior/animations.sui').read_text()
for field, c in (('button_left_blinker', left), ('button_right_blinker', right)):
    assert re.search(r'\b' + field + r':\s*"[^"]+/' + c[0].name + r'"', animations)
for filename in ('man.lions_uk/interior/standard_121h4.sii', 'man.lions_24/interior/standard_121h4_uk.sii'):
    assert 'animations.sui' in (defs / filename).read_text()
shutil.copytree(stage, output)
print(output)
