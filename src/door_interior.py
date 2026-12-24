"""Recover the door indicator timing and original PMA channel layout."""
from pathlib import Path
import struct

CLIPS = {
    'entrance_doors_anim_uk.pma': (
        (7, 8, 9, 10, 11), 33, None,
    ),
    'indicator_entrance_doors_uk.pma': (
        (3, 6), 2, 0.1,
    ),
}


def recover(name, data, skeleton):
    tracks, expected_frames, duration = CLIPS[name]
    version, frames, flags, bones = struct.unpack_from('<IHHI', data)
    times, indices, poses, movement, rotation = struct.unpack_from('<5I', data, 64)
    if (version, frames, flags, bones) != (5, expected_frames, 6, len(tracks)):
        raise ValueError('Unexpected PMA header: ' + name)
    if (skeleton[:4] != b'\x15gmP' or data[12:20] != skeleton[24:32]
            or tracks != tuple(data[indices:poses])
            or max(tracks) >= struct.unpack_from('<I', skeleton, 12)[0]):
        raise ValueError('PMA does not match the generated skeleton: ' + name)
    if (times + 4*frames != indices or poses + 56*frames*bones != movement
            or movement + 12*frames != rotation or len(data) != rotation + 16*frames):
        raise ValueError('Unexpected PMA channel layout: ' + name)
    if any(q != (1, 0, 0, 0) for q in struct.iter_unpack('<4f', data[rotation:])):
        raise ValueError('Optional rotation channel contains motion: ' + name)

    result = bytearray(data[:rotation])
    struct.pack_into('<H', result, 6, 2)
    if duration is not None:
        struct.pack_into('<f', result, 60, duration)
        for i in range(frames):
            struct.pack_into('<f', result, times + 4*i, duration / (frames - 1))
    return bytes(result)


def run(generated_interior, destination):
    skeleton = (generated_interior / 'anim_uk.pmg').read_bytes()
    clips = {name: recover(name, (generated_interior / name).read_bytes(), skeleton)
             for name in CLIPS}
    destination.mkdir()
    for name, data in clips.items():
        with (destination / name).open('xb') as stream:
            stream.write(data)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generated_interior', type=Path)
    parser.add_argument('destination', type=Path)
    run(**vars(parser.parse_args()))
