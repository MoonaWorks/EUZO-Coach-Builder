import os
from pathlib import Path
from struct import unpack_from, pack_into
import shutil
import sys

project = Path('Project')
base = project / 'camera_man'
out = Path(sys.argv[1])
cabins = Path('vehicle/bus/man_lions_uk/cabin')
shutil.copytree(base, out)

for model, material, expected_vertices in (
    ('cab_121h4_uk.pmg', 6, 8409),

):
    path = out / cabins / model
    original = path.read_bytes()
    data = bytearray(original)
    header = unpack_from('<28I', original)
    assert original[:4] == b'\x15gmP'
    pieces = [unpack_from('<25i', original, header[21] + 100 * i) for i in range(header[1])]
    edited = 0
    allowed = set()
    for piece in pieces:
        if piece[4] != material:
            continue
        assert piece[3] == 3
        for i in range(piece[1]):
            start = piece[18] + i * piece[15]
            u1, v1, u2, v2 = unpack_from('<4f', original, start + 8)
            # The rear corner has its own atlas islands, exchanged along U.
            if u1 > 0.8 and model == 'cab_121h4_uk.pmg':
                for offset, value in ((8, 1.8074 - u1), (16, 1.8087 - u2)):
                    pack_into('<f', data, start + offset, value)
                    allowed.update(range(start + offset, start + offset + 4))
            else:
                # The continuous wrap runs from one side over the roof to the other.
                for offset, value in ((12, 1.0183 - v1), (20, 1.50915 - v2)):
                    pack_into('<f', data, start + offset, value)
                    allowed.update(range(start + offset, start + offset + 4))
            edited += 1
    assert edited == expected_vertices
    assert len(data) == len(original)
    assert all(i in allowed for i, (a, b) in enumerate(zip(original, data)) if a != b)
    path.write_bytes(data)
    print(f'{model}: {edited} paint vertices')
