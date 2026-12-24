"""Restore the U orientation of the two verified sticker islands."""
import argparse
from pathlib import Path

import numpy as np

from pmg import M, groups

PIECE = 5
ISLANDS = (8, 90)


def run(source, destination):
    model = M(source)
    piece = model.p[PIECE]
    if tuple(piece[:2]) != (360, 94) or piece[3] != 1:
        raise ValueError('Unexpected sticker layout')
    result = bytearray(model.d)
    u = np.ndarray((piece[1],), '<f4', result, int(piece[18]), (int(piece[15]),))
    reflected = set()
    for _, indices, _ in groups(model, PIECE, 0):
        first = int(indices.min())
        if first in ISLANDS:
            values = u[indices]
            u[indices] = values.min() + values.max() - values
            reflected.add(first)
    if reflected != set(ISLANDS):
        raise ValueError('Expected decal islands were not found')
    with destination.open('xb') as stream:
        stream.write(result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    run(args.source, args.destination)

