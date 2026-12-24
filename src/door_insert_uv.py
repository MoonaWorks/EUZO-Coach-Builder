"""Align the door insert UV coordinates."""
import argparse
from pathlib import Path
import struct

import numpy as np

from pmg import M, attr

PIECE = 15


def run(source, destination):
    mesh = M(source)
    row = mesh.p[PIECE]
    if (int(row[0]), int(row[1]), int(row[3])) != (1374, 469, 2):
        raise ValueError('Unexpected insert topology')
    if not np.all(attr(mesh, PIECE)[:, -8:] == [10]*4 + [255, 0, 0, 0]):
        raise ValueError('Unexpected insert skinning')
    result = bytearray(mesh.d)
    for index, uv in enumerate(mesh.x(PIECE, 18, 2)):
        struct.pack_into('<2f', result, int(row[18])+index*int(row[15]), *(.5+.58*(uv-.5)))
    with destination.open('xb') as stream:
        stream.write(result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    run(**vars(parser.parse_args()))
